from __future__ import annotations

import uuid
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.job import Job
from app.models.saved_job import SavedJob
from app.schemas.job import JobCreate, JobResponse, SavedJobResponse, SavedJobUpdate
from app.utils.security import get_current_user

router = APIRouter(tags=["jobs"])


@router.get("/jobs", response_model=list[JobResponse])
async def list_jobs(
    location: str | None = None,
    employment_type: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[Job]:
    """List jobs with optional metadata filters and pagination."""
    query = select(Job)
    if location:
        query = query.where(Job.location.ilike(f"%{location}%"))
    if employment_type:
        query = query.where(Job.employment_type == employment_type)
    query = query.order_by(Job.posted_at.desc().nullslast(), Job.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    return list(result.scalars().all())


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str, db: AsyncSession = Depends(get_db)) -> Job:
    """Fetch details of a single job by UUID or external_id."""
    if job_id in ("search", "ingest"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not a valid job ID")
    try:
        uid = uuid.UUID(job_id)
        result = await db.execute(select(Job).where(Job.id == uid))
    except ValueError:
        result = await db.execute(select(Job).where(Job.external_id == job_id))

    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return job


@router.post("/saved-jobs", response_model=SavedJobResponse, status_code=status.HTTP_201_CREATED)
@router.post("/jobs/{job_id}/save", response_model=SavedJobResponse, status_code=status.HTTP_201_CREATED)
async def save_job(
    body: dict | None = None,
    job_id: str | None = None,
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SavedJob:
    """Bookmark/save a job for the current user."""
    target_id_str = job_id or (body.get("job_id") if body else None)
    if not target_id_str:
        raise HTTPException(status_code=400, detail="job_id is required")

    try:
        jid = uuid.UUID(str(target_id_str))
    except ValueError:
        res = await db.execute(select(Job).where(Job.external_id == target_id_str))
        found = res.scalar_one_or_none()
        if not found:
            raise HTTPException(status_code=404, detail="Job not found")
        jid = found.id

    # Check if job exists
    job_res = await db.execute(select(Job).where(Job.id == jid))
    job = job_res.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Check duplicate
    existing = await db.execute(
        select(SavedJob).where(SavedJob.user_id == current_user.id, SavedJob.job_id == jid)
    )
    saved = existing.scalar_one_or_none()
    if saved:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Job is already saved")

    notes = body.get("notes") if body else None
    saved = SavedJob(
        id=uuid.uuid4(),
        user_id=current_user.id,
        job_id=jid,
        status="saved",
        notes=notes,
    )
    db.add(saved)
    await db.commit()
    await db.refresh(saved)
    saved.job = job
    return saved


@router.delete("/saved-jobs/{job_id}", status_code=status.HTTP_200_OK)
@router.delete("/jobs/{job_id}/save", status_code=status.HTTP_200_OK)
async def unsave_job(
    job_id: str,
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Remove a job from saved jobs."""
    try:
        target_uuid = uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid job ID format")

    # Could be saved_job id or job_id
    result = await db.execute(
        select(SavedJob).where(
            SavedJob.user_id == current_user.id,
            (SavedJob.id == target_uuid) | (SavedJob.job_id == target_uuid),
        )
    )
    saved = result.scalar_one_or_none()
    if not saved:
        raise HTTPException(status_code=404, detail="Saved job not found")

    await db.delete(saved)
    await db.commit()
    return {"detail": "Job removed from saved"}


@router.get("/saved-jobs", response_model=list[SavedJobResponse])
async def list_saved_jobs(
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[SavedJob]:
    """List all saved jobs for current user."""
    result = await db.execute(
        select(SavedJob)
        .where(SavedJob.user_id == current_user.id)
        .order_by(SavedJob.saved_at.desc())
    )
    saved_jobs = list(result.scalars().all())

    # Attach jobs
    for sj in saved_jobs:
        job_res = await db.execute(select(Job).where(Job.id == sj.job_id))
        sj.job = job_res.scalar_one_or_none()

    return saved_jobs


@router.put("/saved-jobs/{saved_job_id}", response_model=SavedJobResponse)
async def update_saved_job(
    saved_job_id: str,
    payload: SavedJobUpdate,
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SavedJob:
    """Update application status or notes on a saved job."""
    try:
        s_uuid = uuid.UUID(saved_job_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid saved_job_id format")

    result = await db.execute(
        select(SavedJob).where(SavedJob.id == s_uuid, SavedJob.user_id == current_user.id)
    )
    saved = result.scalar_one_or_none()
    if not saved:
        raise HTTPException(status_code=404, detail="Saved job not found")

    if payload.status is not None:
        saved.status = payload.status
    if payload.notes is not None:
        saved.notes = payload.notes

    await db.commit()
    await db.refresh(saved)

    job_res = await db.execute(select(Job).where(Job.id == saved.job_id))
    saved.job = job_res.scalar_one_or_none()
    return saved


@router.post("/jobs/ingest", status_code=status.HTTP_200_OK)
async def ingest_jobs(
    jobs_data: list[JobCreate],
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Ingest/upsert a batch of jobs."""
    ingested = 0
    updated = 0

    for jd in jobs_data:
        existing = None
        if jd.external_id:
            res = await db.execute(select(Job).where(Job.external_id == jd.external_id))
            existing = res.scalar_one_or_none()

        if existing:
            for k, v in jd.model_dump(exclude_none=True).items():
                setattr(existing, k, v)
            updated += 1
        else:
            job = Job(
                id=uuid.uuid4(),
                **jd.model_dump(),
            )
            db.add(job)
            ingested += 1

    await db.commit()
    return {"status": "ok", "ingested": ingested, "updated": updated, "total": len(jobs_data)}
