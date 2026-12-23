#!/usr/bin/env python3
"""
Ingest jobs from a JSON or CSV file into the database.
Usage: python scripts/ingest_jobs.py --file data/sample_jobs.json
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import logging
from pathlib import Path
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ingest")


async def ingest(file_path: str):
    from app.database import AsyncSessionLocal
    from app.models.job import Job
    from sqlalchemy import select

    path = Path(file_path)
    if not path.exists():
        logger.error(f"File does not exist: {file_path}")
        return

    records = []
    if path.suffix.lower() == ".json":
        with open(path, "r", encoding="utf-8") as f:
            records = json.load(f)
    elif path.suffix.lower() == ".csv":
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if "required_skills" in row and isinstance(row["required_skills"], str):
                    row["required_skills"] = [s.strip() for s in row["required_skills"].split(",")]
                records.append(row)
    else:
        logger.error("Unsupported file extension. Use .json or .csv")
        return

    async with AsyncSessionLocal() as db:
        inserted = 0
        updated = 0
        for item in records:
            ext_id = item.get("external_id")
            existing = None
            if ext_id:
                res = await db.execute(select(Job).where(Job.external_id == ext_id))
                existing = res.scalar_one_or_none()

            if existing:
                for k, v in item.items():
                    if hasattr(existing, k) and v is not None:
                        setattr(existing, k, v)
                updated += 1
            else:
                job = Job(
                    id=uuid.uuid4(),
                    external_id=item.get("external_id"),
                    title=item.get("title", "Engineer"),
                    company=item.get("company", "Company"),
                    description=item.get("description", ""),
                    location=item.get("location", "Remote"),
                    employment_type=item.get("employment_type", "full-time"),
                    required_skills=item.get("required_skills", []),
                    experience_required=item.get("experience_required"),
                    salary_range=item.get("salary_range"),
                    application_url=item.get("application_url", ""),
                    source=item.get("source", "import"),
                    is_demo=item.get("is_demo", False),
                )
                db.add(job)
                inserted += 1

        await db.commit()
        logger.info(f"Ingestion complete: {inserted} inserted, {updated} updated.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest jobs from file")
    parser.add_argument("--file", required=True, help="Path to JSON or CSV file")
    args = parser.parse_args()
    asyncio.run(ingest(args.file))
