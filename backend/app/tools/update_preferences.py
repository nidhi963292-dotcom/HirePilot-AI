from __future__ import annotations

import logging
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.preferences import UserPreferences

logger = logging.getLogger(__name__)


async def run_update_preferences(args: dict, user_id: str, db: AsyncSession) -> dict:
    """Tool: update_preferences - update user search and career preferences."""
    try:
        uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
        res = await db.execute(
            select(UserPreferences).where(UserPreferences.user_id == uid)
        )
        prefs = res.scalar_one_or_none()

        if not prefs:
            prefs = UserPreferences(id=uuid.uuid4(), user_id=uid)
            db.add(prefs)

        if "preferred_location" in args and args["preferred_location"] is not None:
            prefs.preferred_location = args["preferred_location"]
        if "job_type" in args and args["job_type"] is not None:
            prefs.job_type = args["job_type"]
        if "desired_roles" in args and args["desired_roles"] is not None:
            prefs.desired_roles = args["desired_roles"]
        if "career_interests" in args and args["career_interests"] is not None:
            prefs.career_interests = args["career_interests"]

        await db.commit()

        return {
            "success": True,
            "message": "Preferences updated successfully",
            "preferences": {
                "preferred_location": prefs.preferred_location,
                "job_type": prefs.job_type,
                "desired_roles": prefs.desired_roles,
                "career_interests": prefs.career_interests,
            },
        }
    except Exception as e:
        logger.error(f"update_preferences tool failed: {e}")
        await db.rollback()
        return {"success": False, "error": str(e)}
