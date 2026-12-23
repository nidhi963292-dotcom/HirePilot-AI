from __future__ import annotations

import uuid

import sqlalchemy as sa
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=sa.text("gen_random_uuid()"),
    )
    external_id: Mapped[str | None] = mapped_column(
        sa.String(255), unique=True, nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(sa.String(500), nullable=False, index=True)
    company: Mapped[str] = mapped_column(sa.String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    location: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    employment_type: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)

    required_skills: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    experience_required: Mapped[str | None] = mapped_column(
        sa.String(100), nullable=True
    )
    salary_range: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    application_url: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    posted_at: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )

    # pgvector embedding (384-dim for all-MiniLM-L6-v2)
    embedding: Mapped[list | None] = mapped_column(Vector(384), nullable=True)

    source: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    is_demo: Mapped[bool] = mapped_column(sa.Boolean, default=False, nullable=False)

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Job id={self.id} title={self.title!r}>"
