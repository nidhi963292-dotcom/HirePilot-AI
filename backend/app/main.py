from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.utils.logging_config import configure_logging, get_logger

# ---------------------------------------------------------------------------
# Logging must be configured before the app boots
# ---------------------------------------------------------------------------
configure_logging(debug=settings.DEBUG)
logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("HirePilot AI API starting up", debug=settings.DEBUG)
    yield
    logger.info("HirePilot AI API shutting down")


# ---------------------------------------------------------------------------
# App instance
# ---------------------------------------------------------------------------
app = FastAPI(
    title="HirePilot AI API",
    version="1.0.0",
    description="AI-powered career platform backend",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, settings.BACKEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
from app.api.auth import router as auth_router
from app.api.resumes import router as resumes_router
from app.api.jobs import router as jobs_router
from app.api.search import router as search_router
from app.api.recommendations import router as recommendations_router
from app.api.agent import router as agent_router
from app.api.preferences import router as preferences_router
from app.api.evaluations import router as evaluations_router

app.include_router(auth_router)
app.include_router(search_router)
app.include_router(jobs_router)
app.include_router(resumes_router)
app.include_router(recommendations_router)
app.include_router(agent_router)
app.include_router(preferences_router)
app.include_router(evaluations_router)


# ---------------------------------------------------------------------------
# Built-in endpoints
# ---------------------------------------------------------------------------
@app.get("/health", tags=["meta"])
async def health() -> dict:
    return {"status": "ok"}


@app.get("/", tags=["meta"])
async def root() -> dict:
    return {"name": "HirePilot AI API", "version": "1.0.0"}
