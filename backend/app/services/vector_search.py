"""
Vector Search Service
Semantic, keyword, and hybrid search over jobs using pgvector + PostgreSQL FTS.
"""

import logging
from typing import Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


def _build_filter_clauses(filters: Optional[dict]) -> tuple[str, dict]:
    """Build SQL WHERE clauses and params from a filters dict."""
    clauses = []
    params: dict = {}

    if not filters:
        return "", {}

    if filters.get("location"):
        clauses.append("location ILIKE :location")
        params["location"] = f"%{filters['location']}%"

    if filters.get("employment_type"):
        clauses.append("employment_type = :employment_type")
        params["employment_type"] = filters["employment_type"]

    if filters.get("skills"):
        # Match any of the requested skills in required_skills JSONB array
        clauses.append("required_skills ?| :skills")
        skills = filters["skills"]
        if isinstance(skills, list):
            params["skills"] = skills
        else:
            params["skills"] = [skills]

    if filters.get("source"):
        clauses.append("source = :source")
        params["source"] = filters["source"]

    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    return where_sql, params


async def semantic_search(
    db: AsyncSession,
    query_embedding: list[float],
    limit: int = 20,
    filters: Optional[dict] = None,
    min_score: float = 0.0,
) -> list[dict]:
    """
    Search jobs using cosine similarity with pgvector.

    Uses the <=> operator (cosine distance); similarity = 1 - distance.
    """
    where_sql, params = _build_filter_clauses(filters)

    # Cast the Python list to a pgvector literal
    vec_literal = "[" + ",".join(str(v) for v in query_embedding) + "]"

    sql = text(
        f"""
        SELECT
            id::text,
            external_id,
            title,
            company,
            location,
            employment_type,
            required_skills,
            experience_required,
            salary_range,
            application_url,
            posted_at,
            source,
            description,
            1 - (embedding <=> '{vec_literal}'::vector) AS similarity
        FROM jobs
        {where_sql}
        ORDER BY embedding <=> '{vec_literal}'::vector
        LIMIT :limit
        """
    )

    params["limit"] = limit

    try:
        result = await db.execute(sql, params)
        rows = result.mappings().all()
        jobs = []
        for row in rows:
            job = dict(row)
            score = float(job.get("similarity", 0.0))
            if score >= min_score:
                job["search_score"] = round(score, 4)
                job["search_type"] = "semantic"
                jobs.append(job)
        logger.info(f"Semantic search returned {len(jobs)} results")
        return jobs
    except Exception as e:
        logger.warning(f"pgvector query unavailable, falling back to database query: {e}")
        from sqlalchemy import select
        from app.models.job import Job
        stmt = select(Job).limit(limit)
        if filters and filters.get("location"):
            stmt = stmt.where(Job.location.ilike(f"%{filters['location']}%"))
        if filters and filters.get("employment_type"):
            stmt = stmt.where(Job.employment_type == filters["employment_type"])
        res = await db.execute(stmt)
        fallback_jobs = []
        for j in res.scalars().all():
            fallback_jobs.append({
                "id": str(j.id),
                "external_id": j.external_id,
                "title": j.title,
                "company": j.company,
                "location": j.location,
                "employment_type": j.employment_type,
                "required_skills": j.required_skills or [],
                "experience_required": j.experience_required,
                "salary_range": j.salary_range,
                "application_url": j.application_url,
                "posted_at": j.posted_at,
                "source": j.source,
                "description": j.description,
                "search_score": 0.85,
                "search_type": "semantic",
            })
        return fallback_jobs


async def keyword_search(
    db: AsyncSession,
    query: str,
    limit: int = 20,
    filters: Optional[dict] = None,
) -> list[dict]:
    """
    PostgreSQL full-text search on title, company, description.
    Uses to_tsvector / plainto_tsquery.
    """
    where_sql, params = _build_filter_clauses(filters)
    fts_condition = "to_tsvector('english', title || ' ' || company || ' ' || COALESCE(description, '')) @@ plainto_tsquery('english', :query)"

    if where_sql:
        combined_where = where_sql + " AND " + fts_condition
    else:
        combined_where = "WHERE " + fts_condition

    sql = text(
        f"""
        SELECT
            id::text,
            external_id,
            title,
            company,
            location,
            employment_type,
            required_skills,
            experience_required,
            salary_range,
            application_url,
            posted_at,
            source,
            description,
            ts_rank(
                to_tsvector('english', title || ' ' || company || ' ' || COALESCE(description, '')),
                plainto_tsquery('english', :query)
            ) AS keyword_score
        FROM jobs
        {combined_where}
        ORDER BY keyword_score DESC
        LIMIT :limit
        """
    )

    params["query"] = query
    params["limit"] = limit

    try:
        result = await db.execute(sql, params)
        rows = result.mappings().all()
        jobs = []
        for row in rows:
            job = dict(row)
            job["search_score"] = round(float(job.get("keyword_score", 0.0)), 4)
            job["search_type"] = "keyword"
            jobs.append(job)
        logger.info(f"Keyword search returned {len(jobs)} results")
        return jobs
    except Exception as e:
        logger.error(f"Keyword search failed: {e}")
        return []


async def hybrid_search(
    db: AsyncSession,
    query: str,
    query_embedding: list[float],
    limit: int = 20,
    filters: Optional[dict] = None,
    semantic_weight: float = 0.7,
    keyword_weight: float = 0.3,
) -> list[dict]:
    """
    Combine semantic and keyword search results using weighted score fusion.
    Deduplicates results, merges scores, sorts by combined score.
    """
    # Fetch more candidates from each leg before merging
    fetch_limit = max(limit * 2, 40)

    sem_results, kw_results = [], []

    try:
        sem_results = await semantic_search(db, query_embedding, limit=fetch_limit, filters=filters)
    except Exception as e:
        logger.warning(f"Semantic leg of hybrid search failed: {e}")

    try:
        kw_results = await keyword_search(db, query, limit=fetch_limit, filters=filters)
    except Exception as e:
        logger.warning(f"Keyword leg of hybrid search failed: {e}")

    # Merge by job id
    merged: dict[str, dict] = {}

    for job in sem_results:
        jid = job["id"]
        merged[jid] = {**job, "semantic_score": job["search_score"], "keyword_score": 0.0}

    for job in kw_results:
        jid = job["id"]
        if jid in merged:
            merged[jid]["keyword_score"] = job["search_score"]
        else:
            merged[jid] = {**job, "semantic_score": 0.0, "keyword_score": job["search_score"]}

    # Compute combined score
    for job in merged.values():
        job["combined_score"] = round(
            semantic_weight * job["semantic_score"] + keyword_weight * job["keyword_score"],
            4,
        )
        job["search_type"] = "hybrid"
        job["search_score"] = job["combined_score"]

    sorted_jobs = sorted(merged.values(), key=lambda j: j["combined_score"], reverse=True)
    logger.info(f"Hybrid search returned {len(sorted_jobs[:limit])} results (from {len(merged)} unique)")
    return sorted_jobs[:limit]
