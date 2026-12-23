from __future__ import annotations

import pytest
from app.services.embedding_service import EmbeddingService


@pytest.mark.asyncio
async def test_preprocess_job():
    job = {
        "title": "Machine Learning Engineer",
        "company": "DeepTech AI",
        "location": "Bengaluru",
        "employment_type": "full-time",
        "description": "Building NLP pipelines.",
        "required_skills": ["Python", "PyTorch"],
    }
    text = EmbeddingService.preprocess_job(job)
    assert "Machine Learning Engineer" in text
    assert "DeepTech AI" in text
    assert "Python, PyTorch" in text


@pytest.mark.asyncio
async def test_preprocess_resume():
    profile = {
        "preferred_role": "AI Engineer",
        "skills": ["Python", "FastAPI", "SQL"],
        "summary": "CS graduate with AI focus.",
        "experience": [{"title": "Intern", "company": "Labs", "description": "NLP"}],
    }
    text = EmbeddingService.preprocess_resume(profile)
    assert "AI Engineer" in text
    assert "Python, FastAPI, SQL" in text


@pytest.mark.asyncio
async def test_embed_empty_text():
    vec = await EmbeddingService.embed_text("")
    assert len(vec) == 384
    assert all(v == 0.0 for v in vec)
