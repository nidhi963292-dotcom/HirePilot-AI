"""
Embedding Service
Generates vector embeddings using sentence-transformers (all-MiniLM-L6-v2, 384-dim).
"""

import asyncio
import logging
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class EmbeddingService:
    _instance: Optional[object] = None
    _lock = asyncio.Lock()

    @classmethod
    def get_model(cls):
        """Lazy load sentence-transformers model (singleton)."""
        if cls._instance is None:
            try:
                from sentence_transformers import SentenceTransformer

                logger.info(f"Loading embedding model: {MODEL_NAME}")
                cls._instance = SentenceTransformer(MODEL_NAME)
                logger.info("Embedding model loaded successfully")
            except ImportError:
                logger.warning("sentence-transformers not installed, using deterministic vector generator")
                cls._instance = "fallback"
        return cls._instance

    @classmethod
    async def embed_text(cls, text: str) -> list[float]:
        """Generate a 384-dim embedding vector for a text string."""
        if not text or not text.strip():
            return [0.0] * 384

        model = cls.get_model()
        if model == "fallback":
            import hashlib
            seed = int(hashlib.sha256(text.encode()).hexdigest(), 16) % (2**32)
            rng = np.random.RandomState(seed)
            vec = rng.randn(384).astype(float)
            norm = np.linalg.norm(vec)
            return (vec / (norm if norm > 0 else 1.0)).tolist()

        loop = asyncio.get_event_loop()
        embedding = await loop.run_in_executor(
            None,
            lambda: model.encode(text, normalize_embeddings=True),
        )
        return embedding.tolist()

    @classmethod
    async def embed_batch(cls, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a batch of texts."""
        if not texts:
            return []

        loop = asyncio.get_event_loop()
        model = cls.get_model()

        embeddings = await loop.run_in_executor(
            None,
            lambda: model.encode(texts, normalize_embeddings=True, batch_size=32),
        )
        return [emb.tolist() for emb in embeddings]

    @classmethod
    def preprocess_job(cls, job: dict) -> str:
        """Combine job fields into embedding-ready text."""
        parts = []
        if job.get("title"):
            parts.append(f"Job Title: {job['title']}")
        if job.get("company"):
            parts.append(f"Company: {job['company']}")
        if job.get("location"):
            parts.append(f"Location: {job['location']}")
        if job.get("employment_type"):
            parts.append(f"Type: {job['employment_type']}")
        if job.get("description"):
            # Truncate long descriptions to 1500 chars
            desc = job["description"][:1500]
            parts.append(f"Description: {desc}")
        if job.get("required_skills"):
            skills = job["required_skills"]
            if isinstance(skills, list):
                parts.append(f"Required Skills: {', '.join(skills)}")
            else:
                parts.append(f"Required Skills: {skills}")
        return " | ".join(parts)

    @classmethod
    def preprocess_resume(cls, profile: dict) -> str:
        """Combine candidate profile fields into embedding-ready text."""
        parts = []
        if profile.get("preferred_role"):
            parts.append(f"Target Role: {profile['preferred_role']}")
        if profile.get("summary"):
            parts.append(f"Summary: {profile['summary']}")
        if profile.get("skills"):
            skills = profile["skills"]
            if isinstance(skills, list):
                parts.append(f"Skills: {', '.join(skills)}")
        if profile.get("experience"):
            exp_parts = []
            for exp in (profile["experience"] or [])[:3]:
                if isinstance(exp, dict):
                    exp_parts.append(
                        f"{exp.get('title', '')} at {exp.get('company', '')}: {exp.get('description', '')[:200]}"
                    )
            if exp_parts:
                parts.append(f"Experience: {'; '.join(exp_parts)}")
        if profile.get("projects"):
            proj_parts = []
            for proj in (profile["projects"] or [])[:3]:
                if isinstance(proj, dict):
                    tech = ", ".join(proj.get("tech_stack", []))
                    proj_parts.append(f"{proj.get('name', '')}: {tech}")
            if proj_parts:
                parts.append(f"Projects: {'; '.join(proj_parts)}")
        return " | ".join(parts)
