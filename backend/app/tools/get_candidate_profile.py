from __future__ import annotations

import logging
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.candidate import CandidateProfile
from app.models.user import User

logger = logging.getLogger(__name__)


async def run_get_candidate_profile(args: dict, user_id: str, db: AsyncSession) -> dict:
    """Tool: get_candidate_profile - retrieve the authenticated user's candidate profile."""
    try:
        uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
        result = await db.execute(
            select(CandidateProfile).where(CandidateProfile.user_id == uid)
        )
        profile = result.scalar_one_or_none()

        if not profile:
            # Fallback to user basic info
            user_result = await db.execute(select(User).where(User.id == uid))
            user = user_result.scalar_one_or_none()
            return {
                "success": True,
                "profile": {
                    "name": user.full_name if user else "Candidate",
                    "email": user.email if user else "",
                    "skills": [],
                    "summary": "No resume uploaded yet.",
                    "profile_complete": False,
                },
            }

        return {
            "success": True,
            "profile": {
                "id": str(profile.id),
                "skills": profile.skills or [],
                "summary": profile.summary,
                "location": profile.location,
                "preferred_role": profile.preferred_role,
                "job_type_preference": profile.job_type_preference,
                "education": profile.education or [],
                "experience": profile.experience or [],
                "projects": profile.projects or [],
                "profile_complete": profile.profile_complete,
            },
        }
    except Exception as e:
        logger.error(f"get_candidate_profile tool failed: {e}")
        return {"success": False, "error": str(e)}
