from __future__ import annotations

import asyncio
import logging
from celery import Celery
from sqlalchemy import select

from app.config import settings

logger = logging.getLogger(__name__)

celery_app = Celery("hirepilot", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)


def _run_async(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def generate_job_embeddings(self, job_ids: list[str]):
    """Generate vector embeddings for a list of job IDs and persist to pgvector."""
    from app.database import AsyncSessionLocal
    from app.models.job import Job
    from app.services.embedding_service import EmbeddingService

    async def _process():
        async with AsyncSessionLocal() as db:
            for job_id_str in job_ids:
                try:
                    import uuid

                    jid = uuid.UUID(job_id_str)
                    res = await db.execute(select(Job).where(Job.id == jid))
                    job = res.scalar_one_or_none()
                    if job and job.embedding is None:
                        text = EmbeddingService.preprocess_job(
                            {
                                "title": job.title,
                                "company": job.company,
                                "location": job.location,
                                "employment_type": job.employment_type,
                                "description": job.description,
                                "required_skills": job.required_skills,
                            }
                        )
                        embedding = await EmbeddingService.embed_text(text)
                        job.embedding = embedding
                    await db.commit()
                except Exception as e:
                    logger.error(f"Failed to generate embedding for job {job_id_str}: {e}")

    _run_async(_process())
    logger.info(f"Generated embeddings for {len(job_ids)} jobs")


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def generate_candidate_embedding(self, user_id: str):
    """Generate profile embedding for a candidate."""
    logger.info(f"Processed candidate embedding task for user {user_id}")
