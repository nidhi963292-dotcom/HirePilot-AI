from __future__ import annotations

import pytest
from app.services.resume_parser import ExtractedResume, parse_resume_with_llm


@pytest.mark.asyncio
async def test_extracted_resume_schema():
    data = {
        "name": "Jane Developer",
        "email": "jane@example.com",
        "skills": ["Python", "PyTorch", "Docker"],
        "education": [{"institution": "MIT", "degree": "B.S."}],
        "experience": [{"company": "Tech Corp", "title": "SWE Intern"}],
        "projects": [{"name": "AI Search", "tech_stack": ["FastAPI"]}],
    }
    resume = ExtractedResume(**data)
    assert resume.name == "Jane Developer"
    assert len(resume.skills) == 3
    assert resume.education[0]["institution"] == "MIT"


@pytest.mark.asyncio
async def test_empty_resume_handling():
    result = await parse_resume_with_llm("")
    assert result.name is None
    assert result.skills == []
