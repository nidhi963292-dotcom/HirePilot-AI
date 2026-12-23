#!/usr/bin/env python3
"""
Database Seeding Script for HirePilot AI.
Loads 100 sample jobs and creates demo candidate/user account.
Usage: python scripts/seed_database.py
"""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
import sys
import uuid

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("seed")


async def seed():
    from app.database import AsyncSessionLocal, Base, engine
    from app.models.candidate import CandidateProfile
    from app.models.job import Job
    from app.models.preferences import UserPreferences
    from app.models.user import User
    from app.utils.security import hash_password
    from sqlalchemy import select, text

    logger.info("Ensuring database tables and extensions...")
    async with engine.begin() as conn:
        try:
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        except Exception as e:
            logger.warning(f"Vector extension notice: {e}")
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Create or update demo user
        user_res = await db.execute(select(User).where(User.email == "demo@hirepilot.ai"))
        user = user_res.scalar_one_or_none()

        if not user:
            user = User(
                id=uuid.uuid4(),
                email="demo@hirepilot.ai",
                hashed_password=hash_password("DemoPass123!"),
                full_name="Alex Morgan",
                is_active=True,
            )
            db.add(user)
            await db.flush()

            # Create candidate profile
            profile = CandidateProfile(
                id=uuid.uuid4(),
                user_id=user.id,
                skills=[
                    "Python",
                    "FastAPI",
                    "PyTorch",
                    "Machine Learning",
                    "PostgreSQL",
                    "Docker",
                    "React",
                    "TypeScript",
                ],
                education=[
                    {
                        "institution": "Stanford University",
                        "degree": "B.S. in Computer Science",
                        "year": "2025",
                        "gpa": "3.8",
                    }
                ],
                experience=[
                    {
                        "company": "Apex AI Labs",
                        "title": "Machine Learning Intern",
                        "duration": "Summer 2025",
                        "description": "Developed transformer model fine-tuning pipelines and deployed embeddings on pgvector.",
                    }
                ],
                projects=[
                    {
                        "name": "HirePilot AI",
                        "description": "Agentic career discovery engine using hybrid search and LLMs.",
                        "tech_stack": ["FastAPI", "Next.js", "Gemini", "pgvector"],
                    }
                ],
                summary="AI & Backend Software Engineer passionate about NLP, search engines, and intelligent agent workflows.",
                location="Bengaluru, India",
                preferred_role="Machine Learning Engineer Intern",
                job_type_preference="internship",
                profile_complete=True,
            )
            db.add(profile)

            # Create preferences
            prefs = UserPreferences(
                id=uuid.uuid4(),
                user_id=user.id,
                preferred_location="Bengaluru, India",
                job_type="internship",
                desired_roles=["Machine Learning Engineer", "Backend Developer", "AI Engineer"],
                career_interests=["Generative AI", "Vector Search", "MLOps"],
            )
            db.add(prefs)
            logger.info("Demo user created: demo@hirepilot.ai / DemoPass123!")

        # Ingest sample jobs from data/sample_jobs.json
        data_path = Path(__file__).resolve().parent.parent / "data" / "sample_jobs.json"
        if data_path.exists():
            with open(data_path, "r", encoding="utf-8") as f:
                jobs_data = json.load(f)

            loaded = 0
            for item in jobs_data:
                ext_id = item.get("external_id")
                existing = None
                if ext_id:
                    check = await db.execute(select(Job).where(Job.external_id == ext_id))
                    existing = check.scalar_one_or_none()

                if not existing:
                    job = Job(
                        id=uuid.uuid4(),
                        external_id=item.get("external_id"),
                        title=item.get("title", "Software Engineer"),
                        company=item.get("company", "Tech Co"),
                        description=item.get("description", ""),
                        location=item.get("location", "Remote"),
                        employment_type=item.get("employment_type", "full-time"),
                        required_skills=item.get("required_skills", []),
                        experience_required=item.get("experience_required"),
                        salary_range=item.get("salary_range"),
                        application_url=item.get("application_url", "https://demo.hirepilot.ai"),
                        source="demo",
                        is_demo=True,
                    )
                    db.add(job)
                    loaded += 1

            await db.commit()
            logger.info(f"Seeded {loaded} demo jobs successfully!")
        else:
            logger.warning(f"File not found: {data_path}")

    logger.info("Database seeding complete!")


if __name__ == "__main__":
    asyncio.run(seed())
