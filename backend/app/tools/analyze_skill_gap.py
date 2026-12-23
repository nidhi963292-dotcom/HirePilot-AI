from __future__ import annotations

import logging
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.candidate import CandidateProfile
from app.models.job import Job
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)


async def run_analyze_skill_gap(args: dict, user_id: str, db: AsyncSession) -> dict:
    """Tool: analyze_skill_gap - analyze skill overlap and generate roadmap for a job."""
    job_id_str = args.get("job_id")
    if not job_id_str:
        return {"success": False, "error": "job_id is required"}

    try:
        uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
        jid = uuid.UUID(job_id_str) if isinstance(job_id_str, str) else job_id_str

        # Get job
        job_res = await db.execute(select(Job).where(Job.id == jid))
        job = job_res.scalar_one_or_none()
        if not job:
            return {"success": False, "error": f"Job {job_id_str} not found"}

        # Get candidate
        prof_res = await db.execute(select(CandidateProfile).where(CandidateProfile.user_id == uid))
        profile = prof_res.scalar_one_or_none()

        cand_skills = profile.skills if profile and profile.skills else []
        if isinstance(cand_skills, dict):
            cand_skills = list(cand_skills.keys())
        req_skills = job.required_skills or []

        llm_service = LLMService()
        job_dict = {
            "title": job.title,
            "company": job.company,
            "description": job.description,
            "required_skills": req_skills,
        }
        analysis = await llm_service.generate_skill_gap_analysis(
            candidate_skills=cand_skills,
            required_skills=req_skills,
            job=job_dict,
        )

        return {
            "success": True,
            "job_title": job.title,
            "company": job.company,
            "analysis": analysis,
        }
    except Exception as e:
        logger.error(f"analyze_skill_gap tool failed: {e}")
        return {"success": False, "error": str(e)}
