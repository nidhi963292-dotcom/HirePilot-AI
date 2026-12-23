from __future__ import annotations

import logging
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.embedding_service import EmbeddingService
from app.services.vector_search import hybrid_search

logger = logging.getLogger(__name__)


async def run_search_jobs(args: dict, user_id: str, db: AsyncSession) -> dict:
    """Tool: search_jobs - search for jobs matching a query using hybrid retrieval."""
    query = args.get("query", "")
    location = args.get("location")
    job_type = args.get("job_type")
    limit = min(int(args.get("limit", 10)), 20)

    if not query:
        return {"success": False, "error": "Query is required for search_jobs"}

    try:
        query_embedding = await EmbeddingService.embed_text(query)
        filters = {}
        if location:
            filters["location"] = location
        if job_type:
            filters["employment_type"] = job_type

        results = await hybrid_search(
            db=db,
            query=query,
            query_embedding=query_embedding,
            limit=limit,
            filters=filters if filters else None,
        )

        jobs = [
            {
                "id": str(r.get("id", "")),
                "external_id": r.get("external_id"),
                "title": r.get("title", ""),
                "company": r.get("company", ""),
                "location": r.get("location", ""),
                "employment_type": r.get("employment_type", ""),
                "required_skills": r.get("required_skills", []),
                "salary_range": r.get("salary_range"),
                "match_score": r.get("search_score", 0.0),
            }
            for r in results
        ]

        return {"success": True, "jobs": jobs, "count": len(jobs)}
    except Exception as e:
        logger.error(f"search_jobs tool failed: {e}")
        return {"success": False, "error": str(e)}
