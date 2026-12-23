"""
LLM Service
Wraps Gemini API calls with retry logic, timeout handling, and structured output utilities.
"""

import asyncio
import json
import logging
import time
from typing import Optional, Type

from google import genai
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
BASE_BACKOFF = 1.5  # seconds


class LLMService:
    def __init__(self):
        from app.config import settings

        self.client = (
            genai.Client(api_key=settings.GEMINI_API_KEY, http_options={"timeout": 20000})
            if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip()
            else None
        )
        self.model = settings.GEMINI_MODEL

    async def _call_with_retry(
        self,
        prompt: str,
        system_instruction: str,
        timeout: float = 30.0,
    ) -> str:
        """Call Gemini with exponential backoff retry on rate limits and transient errors."""
        if not self.client:
            raise RuntimeError("Gemini API key is not configured in backend/.env")

        last_exc: Optional[Exception] = None

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                loop = asyncio.get_event_loop()
                interaction = await asyncio.wait_for(
                    loop.run_in_executor(
                        None,
                        lambda: self.client.interactions.create(
                            model=self.model,
                            input=prompt,
                            system_instruction=system_instruction,
                            store=False,
                        ),
                    ),
                    timeout=timeout,
                )
                output = (
                    getattr(interaction, "output_text", None)
                    or getattr(interaction, "output", None)
                    or str(interaction)
                )
                return output

            except asyncio.TimeoutError:
                logger.warning(f"LLM call timed out on attempt {attempt}/{MAX_RETRIES}")
                last_exc = asyncio.TimeoutError("LLM call timed out")

            except Exception as e:
                err_str = str(e).lower()
                if "429" in err_str or "rate" in err_str or "quota" in err_str:
                    wait = BASE_BACKOFF ** attempt
                    logger.warning(f"Rate limit hit on attempt {attempt}; backing off {wait:.1f}s")
                    await asyncio.sleep(wait)
                    last_exc = e
                elif "5" in err_str[:3]:  # 5xx server errors
                    wait = BASE_BACKOFF ** attempt
                    logger.warning(f"Server error on attempt {attempt}; backing off {wait:.1f}s: {e}")
                    await asyncio.sleep(wait)
                    last_exc = e
                else:
                    logger.error(f"Non-retryable LLM error: {e}")
                    raise

        raise RuntimeError(f"LLM call failed after {MAX_RETRIES} attempts") from last_exc

    async def generate_job_explanation(
        self,
        job: dict,
        candidate_profile: dict,
        match_score: float,
    ) -> str:
        """Generate a 2-3 sentence factual explanation of why this job matches the candidate."""
        system = (
            "You are a career advisor. Write 2-3 concise sentences explaining why a job matches a candidate. "
            "Be factual and specific. Only reference skills and information actually provided. "
            "Do NOT invent requirements or qualifications. Keep it encouraging but accurate."
        )

        candidate_skills = candidate_profile.get("skills", [])
        job_skills = job.get("required_skills", [])
        matching = sorted(set(s.lower() for s in candidate_skills) & set(s.lower() for s in job_skills))

        prompt = (
            f"Job: {job.get('title')} at {job.get('company')} ({job.get('location')})\n"
            f"Match Score: {match_score:.0%}\n"
            f"Matching Skills: {', '.join(matching) or 'general fit'}\n"
            f"Candidate Summary: {candidate_profile.get('summary', 'N/A')[:300]}\n"
            f"Job Description (excerpt): {str(job.get('description', ''))[:400]}\n\n"
            "Explain in 2-3 sentences why this job is a good match."
        )

        try:
            return await self._call_with_retry(prompt, system)
        except Exception as e:
            logger.error(f"Job explanation generation failed: {e}")
            return f"This {job.get('title')} role at {job.get('company')} aligns with your profile with a {match_score:.0%} match score."

    async def generate_skill_gap_analysis(
        self,
        candidate_skills: list[str],
        required_skills: list[str],
        job: dict,
    ) -> dict:
        """Generate structured skill gap analysis with learning roadmap."""
        system = (
            "You are a career coach specializing in skill gap analysis. "
            "Return ONLY valid JSON — no markdown, no explanation. "
            "Schema: {missing_skills: [], matching_skills: [], priority_missing: [], "
            "learning_roadmap: [{skill, resource, estimated_weeks}], explanation: string}"
        )

        cand_set = {s.lower().strip() for s in candidate_skills}
        req_set = {s.lower().strip() for s in required_skills}
        matching = sorted(cand_set & req_set)
        missing = sorted(req_set - cand_set)

        prompt = (
            f"Job: {job.get('title')} at {job.get('company')}\n"
            f"Candidate Skills: {', '.join(candidate_skills)}\n"
            f"Required Skills: {', '.join(required_skills)}\n"
            f"Already Matching: {', '.join(matching)}\n"
            f"Missing Skills: {', '.join(missing)}\n\n"
            "Provide a skill gap analysis and learning roadmap. "
            "For priority_missing, pick the top 3 most impactful missing skills. "
            "For each skill in the roadmap include a recommended free/paid resource and time estimate."
        )

        try:
            raw = await self._call_with_retry(prompt, system)
            cleaned = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Skill gap analysis failed: {e}")
            return {
                "missing_skills": missing,
                "matching_skills": matching,
                "priority_missing": missing[:3],
                "learning_roadmap": [],
                "explanation": f"You match {len(matching)} of {len(req_set)} required skills.",
            }

    async def validate_json_response(self, response: str, schema: Type[BaseModel]) -> Optional[dict]:
        """Validate an LLM JSON response string against a Pydantic schema."""
        try:
            cleaned = response.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
            data = json.loads(cleaned)
            validated = schema(**data)
            return validated.model_dump()
        except (json.JSONDecodeError, ValidationError) as e:
            logger.error(f"JSON validation against {schema.__name__} failed: {e}")
            return None
