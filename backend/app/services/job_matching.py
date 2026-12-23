"""
Job Matching Service
Top-level orchestrator: embed candidate profile, run hybrid search, rank results.
"""

import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.embedding_service import EmbeddingService
from app.services.vector_search import hybrid_search
from app.services.ranking_service import rank_jobs

logger = logging.getLogger(__name__)


async def match_jobs_for_candidate(
    db: AsyncSession,
    candidate_profile: dict,
    query: Optional[str] = None,
    filters: Optional[dict] = None,
    limit: int = 20,
) -> list[dict]:
    """
    Full pipeline: embed candidate profile → hybrid search → rank.

    Args:
        db: Async DB session
        candidate_profile: Dict with skills, experience, projects, summary, etc.
        query: Optional free-text query override (defaults to profile-based text)
        filters: Optional metadata filters (location, employment_type, skills)
        limit: Max results to return

    Returns:
        Ranked list of job dicts with match_score and skill info.
    """
    # Build embedding text from candidate profile
    profile_text = EmbeddingService.preprocess_resume(candidate_profile)
    if query:
        # Blend query with profile text for better targeting
        profile_text = f"{query} | {profile_text}"

    if not profile_text.strip():
        logger.warning("Empty profile text; returning empty match list")
        return []

    logger.info(f"Generating candidate embedding for matching (text length={len(profile_text)})")
    query_embedding = await EmbeddingService.embed_text(profile_text)

    # Run hybrid search
    search_query = query or (candidate_profile.get("preferred_role") or "software engineer")
    raw_results = await hybrid_search(
        db=db,
        query=search_query,
        query_embedding=query_embedding,
        limit=limit * 2,  # Fetch extras before ranking cutoff
        filters=filters,
    )

    if not raw_results:
        logger.info("No search results found for candidate")
        return []

    # Rank and score
    ranked = await rank_jobs(jobs_with_similarity=raw_results, candidate_profile=candidate_profile)
    return ranked[:limit]
