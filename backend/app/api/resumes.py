from __future__ import annotations

import uuid
from typing import Any
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.candidate import CandidateProfile
from app.schemas.candidate import CandidateProfileResponse, CandidateProfileUpdate
from app.services.resume_parser import parse_resume
from app.utils.security import get_current_user

router = APIRouter(tags=["resumes"])


@router.post("/profile/resume", response_model=CandidateProfileResponse)
@router.post("/resumes/upload", response_model=CandidateProfileResponse)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CandidateProfile:
    """Upload and parse a PDF resume using PyMuPDF and Gemini."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported.",
        )

    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size exceeds maximum 10MB limit.",
        )

    try:
        extracted = await parse_resume(file_bytes=content, filename=file.filename)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Resume parsing failed: {str(e)}",
        )

    # Upsert CandidateProfile
    result = await db.execute(
        select(CandidateProfile).where(CandidateProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if not profile:
        profile = CandidateProfile(
            id=uuid.uuid4(),
            user_id=current_user.id,
        )
        db.add(profile)

    profile.skills = extracted.skills or []
    profile.education = extracted.education or []
    profile.experience = extracted.experience or []
    profile.projects = extracted.projects or []
    profile.summary = extracted.summary or ""
    if extracted.location:
        profile.location = extracted.location
    profile.resume_filename = file.filename
    profile.raw_extracted = extracted.model_dump()
    profile.profile_complete = bool(extracted.skills or extracted.summary)

    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/profile", response_model=CandidateProfileResponse)
@router.get("/resumes/profile", response_model=CandidateProfileResponse)
async def get_profile(
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CandidateProfile:
    """Get the candidate profile of the authenticated user."""
    result = await db.execute(
        select(CandidateProfile).where(CandidateProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        # Create empty profile
        profile = CandidateProfile(
            id=uuid.uuid4(),
            user_id=current_user.id,
            skills=[],
            education=[],
            experience=[],
            projects=[],
            summary="",
            profile_complete=False,
        )
        db.add(profile)
        await db.commit()
        await db.refresh(profile)
    return profile


@router.put("/profile", response_model=CandidateProfileResponse)
async def update_profile(
    payload: CandidateProfileUpdate,
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CandidateProfile:
    """Update editable fields of candidate profile."""
    result = await db.execute(
        select(CandidateProfile).where(CandidateProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        profile = CandidateProfile(id=uuid.uuid4(), user_id=current_user.id)
        db.add(profile)

    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(profile, field, val)

    if profile.skills and len(profile.skills) > 0:
        profile.profile_complete = True

    await db.commit()
    await db.refresh(profile)
    return profile
