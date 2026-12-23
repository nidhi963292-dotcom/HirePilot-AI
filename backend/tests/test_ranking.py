from __future__ import annotations

import pytest
from app.services.ranking_service import (
    compute_preference_compatibility,
    compute_skill_compatibility,
    rank_jobs,
)


@pytest.mark.asyncio
async def test_compute_skill_compatibility():
    cand_skills = ["Python", "PyTorch", "SQL"]
    req_skills = ["python", "pytorch", "docker", "kubernetes"]

    # 2 matching out of 5 total unique
    score = await compute_skill_compatibility(cand_skills, req_skills)
    assert 0.0 < score < 1.0

    # Perfect overlap
    perfect = await compute_skill_compatibility(["python", "sql"], ["Python", "SQL"])
    assert perfect == 1.0

    # No requirements
    empty_req = await compute_skill_compatibility(["python"], [])
    assert empty_req == 1.0


@pytest.mark.asyncio
async def test_compute_preference_compatibility():
    # Exact match
    score = await compute_preference_compatibility(
        candidate_location="Bengaluru",
        candidate_job_type="internship",
        job_location="Bengaluru",
        job_employment_type="internship",
    )
    assert score == 1.0

    # Remote compatibility
    remote_score = await compute_preference_compatibility(
        candidate_location="Bengaluru",
        candidate_job_type="full-time",
        job_location="Remote",
        job_employment_type="full-time",
    )
    assert remote_score >= 0.8


@pytest.mark.asyncio
async def test_rank_jobs_multi_factor():
    cand_profile = {
        "skills": ["Python", "FastAPI"],
        "location": "Bengaluru",
        "job_type_preference": "internship",
    }
    jobs = [
        {
            "id": "1",
            "title": "Python Intern",
            "required_skills": ["Python", "FastAPI"],
            "location": "Bengaluru",
            "employment_type": "internship",
            "search_score": 0.9,
        },
        {
            "id": "2",
            "title": "Java Architect",
            "required_skills": ["Java", "Spring"],
            "location": "London",
            "employment_type": "full-time",
            "search_score": 0.2,
        },
    ]

    ranked = await rank_jobs(jobs, cand_profile)
    assert len(ranked) == 2
    assert ranked[0]["id"] == "1"
    assert ranked[0]["match_score"] > ranked[1]["match_score"]
    assert "matching_skills" in ranked[0]
