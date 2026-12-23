from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Sub-item schemas (for nested JSONB fields)
# ---------------------------------------------------------------------------


class EducationItem(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    institution: str
    degree: str | None = None
    field_of_study: str | None = None
    start_year: int | None = None
    end_year: int | None = None
    gpa: str | None = None


class ExperienceItem(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    company: str
    title: str
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)


class ProjectItem(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)
    url: str | None = None


# ---------------------------------------------------------------------------
# CRUD schemas
# ---------------------------------------------------------------------------


class CandidateProfileCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    skills: list[str] | list[dict[str, Any]] | dict[str, Any] | None = None
    education: list[EducationItem] | list[dict[str, Any]] | None = None
    experience: list[ExperienceItem] | list[dict[str, Any]] | None = None
    projects: list[ProjectItem] | list[dict[str, Any]] | None = None
    summary: str | None = None
    location: str | None = None
    preferred_role: str | None = None
    job_type_preference: str | None = None
    resume_filename: str | None = None


class CandidateProfileUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    skills: list[str] | list[dict[str, Any]] | dict[str, Any] | None = None
    education: list[EducationItem] | list[dict[str, Any]] | None = None
    experience: list[ExperienceItem] | list[dict[str, Any]] | None = None
    projects: list[ProjectItem] | list[dict[str, Any]] | None = None
    summary: str | None = None
    location: str | None = None
    preferred_role: str | None = None
    job_type_preference: str | None = None
    resume_filename: str | None = None


class CandidateProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    skills: Any = None
    education: list[Any] | None = None
    experience: list[Any] | None = None
    projects: list[Any] | None = None
    summary: str | None = None
    location: str | None = None
    preferred_role: str | None = None
    job_type_preference: str | None = None
    resume_filename: str | None = None
    profile_complete: bool = False
    updated_at: datetime | None = None
