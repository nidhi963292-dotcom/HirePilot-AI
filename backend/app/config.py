from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:password@localhost:5432/hirepilot",
        description="Async PostgreSQL connection URL (asyncpg driver)",
    )

    # Redis
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL for caching and Celery broker",
    )

    # Google Gemini
    GEMINI_API_KEY: str = Field(
        default="",
        description="Google Gemini API key for AI features",
    )
    GEMINI_MODEL: str = Field(
        default="gemini-2.5-flash",
        description="Primary Gemini model for Interactions API calls",
    )

    # JWT
    JWT_SECRET_KEY: str = Field(
        default="change-me-in-production",
        description="Secret key for signing JWT tokens",
    )
    JWT_ALGORITHM: str = Field(default="HS256", description="JWT signing algorithm")
    JWT_EXPIRY_MINUTES: int = Field(
        default=1440, description="JWT token expiry in minutes (default 24 h)"
    )

    # URLs
    FRONTEND_URL: str = Field(
        default="http://localhost:3000", description="Frontend origin for CORS"
    )
    BACKEND_URL: str = Field(
        default="http://localhost:8000", description="Backend base URL"
    )

    # ML / Embeddings
    EMBEDDING_MODEL: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Sentence-transformer model used for job/profile embeddings",
    )

    # Scoring weights (must sum to 1.0)
    WEIGHT_SEMANTIC: float = Field(
        default=0.60, description="Weight for semantic similarity in job matching"
    )
    WEIGHT_SKILL: float = Field(
        default=0.25, description="Weight for skill overlap in job matching"
    )
    WEIGHT_PREFERENCE: float = Field(
        default=0.15, description="Weight for preference alignment in job matching"
    )

    # Upload limits
    MAX_UPLOAD_SIZE_MB: int = Field(
        default=10, description="Maximum allowed resume upload size in megabytes"
    )

    # Debug
    DEBUG: bool = Field(default=False, description="Enable debug mode")


settings = Settings()
