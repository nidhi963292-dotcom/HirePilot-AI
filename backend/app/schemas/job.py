from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Job schemas
# ---------------------------------------------------------------------------


class JobCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    external_id: str | None = None
    title: str
    company: str
    description: str | None = None
    location: str | None = None
    employment_type: str | None = None
    required_skills: list[str] | None = None
    experience_required: str | None = None
    salary_range: str | None = None
    application_url: str | None = None
    posted_at: datetime | None = None
    source: str | None = "demo"
    is_demo: bool = True


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    external_id: str | None = None
    title: str
    company: str
    description: str | None = None
    location: str | None = None
    employment_type: str | None = None
    required_skills: list[Any] | None = None
    experience_required: str | None = None
    salary_range: str | None = None
    application_url: str | None = None
    posted_at: datetime | None = None
    source: str | None = None
    is_demo: bool = False
    created_at: datetime | None = None
    match_score: float | None = None
    match_explanation: str | None = None


class JobSearchParams(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    query: str | None = None
    location: str | None = None
    employment_type: str | None = None
    skills: list[str] | None = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


# ---------------------------------------------------------------------------
# Saved job schemas
# ---------------------------------------------------------------------------


class SavedJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    job_id: uuid.UUID
    status: str
    notes: str | None = None
    saved_at: datetime
    job: JobResponse | None = None


class SavedJobUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    status: str | None = None
    notes: str | None = None
