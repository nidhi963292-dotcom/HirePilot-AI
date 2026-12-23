from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.candidate import CandidateProfile
from app.services.job_matching import match_jobs_for_candidate
from app.utils.security import get_current_user

router = APIRouter(tags=["recommendations"])


@router.get("/recommendations")
async def get_recommendations(
    limit: int = Query(10, ge=1, le=50),
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """
    Generate personalized job recommendations for the authenticated candidate
    using multi-factor weighted ranking:
    Final Score = 0.60 * Semantic + 0.25 * Skills + 0.15 * Preferences.
    """
    # Fetch profile
    result = await db.execute(
        select(CandidateProfile).where(CandidateProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    cand_dict: dict[str, Any] = {
        "skills": profile.skills if profile and profile.skills else [],
        "preferred_role": profile.preferred_role if profile else None,
        "location": profile.location if profile else None,
        "job_type_preference": profile.job_type_preference if profile else None,
        "summary": profile.summary if profile else "",
        "experience": profile.experience if profile else [],
        "projects": profile.projects if profile else [],
    }

    ranked_jobs = await match_jobs_for_candidate(
        db=db,
        candidate_profile=cand_dict,
        limit=limit,
    )

    return {
        "jobs": ranked_jobs,
        "total": len(ranked_jobs),
        "weights": {
            "semantic": 0.60,
            "skill": 0.25,
            "preference": 0.15,
        },
    }
