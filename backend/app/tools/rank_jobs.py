from __future__ import annotations

import logging
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.candidate import CandidateProfile
from app.models.job import Job
from app.services.ranking_service import rank_jobs

logger = logging.getLogger(__name__)


async def run_rank_jobs(args: dict, user_id: str, db: AsyncSession) -> dict:
    """Tool: rank_jobs - rank a list of job IDs based on candidate profile."""
    job_ids = args.get("job_ids", [])
    if not job_ids:
        return {"success": False, "error": "job_ids list is required"}

    try:
        uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
        prof_res = await db.execute(
            select(CandidateProfile).where(CandidateProfile.user_id == uid)
        )
        profile = prof_res.scalar_one_or_none()
        cand_dict = {
            "skills": profile.skills if profile else [],
            "location": profile.location if profile else None,
            "job_type_preference": profile.job_type_preference if profile else None,
        }

        # Fetch jobs
        parsed_uuids = []
        for jid in job_ids:
            try:
                parsed_uuids.append(uuid.UUID(jid))
            except (ValueError, TypeError):
                continue

        if not parsed_uuids:
            return {"success": False, "error": "No valid job UUIDs provided"}

        jobs_res = await db.execute(select(Job).where(Job.id.in_(parsed_uuids)))
        jobs_list = jobs_res.scalars().all()

        job_dicts = [
            {
                "id": str(j.id),
                "external_id": j.external_id,
                "title": j.title,
                "company": j.company,
                "location": j.location,
                "employment_type": j.employment_type,
                "required_skills": j.required_skills or [],
                "salary_range": j.salary_range,
                "search_score": 0.8,  # baseline similarity
            }
            for j in jobs_list
        ]

        ranked = await rank_jobs(job_dicts, cand_dict)
        return {
            "success": True,
            "ranked_jobs": ranked,
            "count": len(ranked),
        }
    except Exception as e:
        logger.error(f"rank_jobs tool failed: {e}")
        return {"success": False, "error": str(e)}
