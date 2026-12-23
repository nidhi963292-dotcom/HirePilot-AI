from __future__ import annotations

import logging
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job
from app.models.saved_job import SavedJob

logger = logging.getLogger(__name__)


async def run_save_job(args: dict, user_id: str, db: AsyncSession) -> dict:
    """Tool: save_job - bookmark/save a job for the current user."""
    job_id_str = args.get("job_id")
    notes = args.get("notes")

    if not job_id_str:
        return {"success": False, "error": "job_id is required"}

    try:
        uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
        jid = uuid.UUID(job_id_str) if isinstance(job_id_str, str) else job_id_str

        # Verify job exists
        job_res = await db.execute(select(Job).where(Job.id == jid))
        job = job_res.scalar_one_or_none()
        if not job:
            return {"success": False, "error": f"Job {job_id_str} not found"}

        # Check existing
        existing = await db.execute(
            select(SavedJob).where(SavedJob.user_id == uid, SavedJob.job_id == jid)
        )
        saved = existing.scalar_one_or_none()
        if saved:
            return {
                "success": True,
                "message": f"Job '{job.title}' at {job.company} was already saved.",
                "job_id": str(jid),
                "title": job.title,
                "company": job.company,
            }

        new_saved = SavedJob(
            user_id=uid,
            job_id=jid,
            status="saved",
            notes=notes,
        )
        db.add(new_saved)
        await db.commit()

        return {
            "success": True,
            "message": f"Successfully saved job '{job.title}' at {job.company}.",
            "job_id": str(jid),
            "title": job.title,
            "company": job.company,
        }
    except Exception as e:
        logger.error(f"save_job tool failed: {e}")
        await db.rollback()
        return {"success": False, "error": str(e)}
