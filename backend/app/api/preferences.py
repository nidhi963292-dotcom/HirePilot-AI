from __future__ import annotations

import uuid
from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.preferences import UserPreferences
from app.utils.security import get_current_user

router = APIRouter(tags=["preferences"])


@router.get("/preferences")
async def get_preferences(
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get career preferences for authenticated user."""
    result = await db.execute(
        select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    )
    prefs = result.scalar_one_or_none()
    if not prefs:
        prefs = UserPreferences(id=uuid.uuid4(), user_id=current_user.id)
        db.add(prefs)
        await db.commit()
        await db.refresh(prefs)

    return {
        "preferred_location": prefs.preferred_location or "",
        "job_type": prefs.job_type or "",
        "desired_roles": prefs.desired_roles or [],
        "career_interests": prefs.career_interests or [],
        "updated_at": prefs.updated_at.isoformat() if prefs.updated_at else None,
    }


@router.put("/preferences")
async def update_preferences(
    payload: dict[str, Any],
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Update career preferences."""
    result = await db.execute(
        select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    )
    prefs = result.scalar_one_or_none()
    if not prefs:
        prefs = UserPreferences(id=uuid.uuid4(), user_id=current_user.id)
        db.add(prefs)

    if "preferred_location" in payload:
        prefs.preferred_location = payload["preferred_location"]
    if "job_type" in payload:
        prefs.job_type = payload["job_type"]
    if "desired_roles" in payload:
        prefs.desired_roles = payload["desired_roles"]
    if "career_interests" in payload:
        prefs.career_interests = payload["career_interests"]

    await db.commit()
    await db.refresh(prefs)

    return {
        "preferred_location": prefs.preferred_location,
        "job_type": prefs.job_type,
        "desired_roles": prefs.desired_roles,
        "career_interests": prefs.career_interests,
        "updated_at": prefs.updated_at.isoformat() if prefs.updated_at else None,
    }
