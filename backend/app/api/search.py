from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.embedding_service import EmbeddingService
from app.services.vector_search import hybrid_search

router = APIRouter(tags=["search"])


@router.get("/search/jobs")
@router.get("/jobs/search")
async def search_jobs(
    q: str = Query(..., description="Natural language search query"),
    location: str | None = Query(None),
    job_type: str | None = Query(None),
    min_match_score: float = Query(0.0, ge=0.0, le=1.0),
    limit: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """
    Semantic + keyword hybrid search for jobs.
    Embeds the user query, searches pgvector, performs PostgreSQL full-text search,
    and returns fused, ranked job listings.
    """
    filters = {}
    if location:
        filters["location"] = location
    if job_type:
        filters["employment_type"] = job_type

    query_embedding = await EmbeddingService.embed_text(q)

    results = await hybrid_search(
        db=db,
        query=q,
        query_embedding=query_embedding,
        limit=limit,
        filters=filters if filters else None,
        semantic_weight=0.7,
        keyword_weight=0.3,
    )

    # Filter by minimum score if specified
    filtered = [j for j in results if float(j.get("search_score", 0)) >= min_match_score]

    return {
        "jobs": filtered,
        "total": len(filtered),
        "query": q,
    }
