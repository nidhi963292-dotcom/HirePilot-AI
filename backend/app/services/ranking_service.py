"""
Ranking Service
Multi-factor job ranking: semantic similarity + skill compatibility + preference match.
"""

import logging
from difflib import SequenceMatcher
from typing import Optional

logger = logging.getLogger(__name__)


async def compute_skill_compatibility(
    candidate_skills: list[str],
    required_skills: list[str],
) -> float:
    """
    Compute normalized skill overlap score using Jaccard similarity.
    Returns float in [0, 1].
    """
    if not required_skills:
        return 1.0  # No requirements → perfect match

    cand_set = {s.lower().strip() for s in candidate_skills if s}
    req_set = {s.lower().strip() for s in required_skills if s}

    if not req_set:
        return 1.0

    intersection = cand_set & req_set
    union = cand_set | req_set

    jaccard = len(intersection) / len(union) if union else 0.0
    return round(jaccard, 4)


def _fuzzy_location_match(loc1: Optional[str], loc2: Optional[str]) -> float:
    """Fuzzy string similarity between two location strings."""
    if not loc1 or not loc2:
        return 0.0
    l1 = loc1.lower().strip()
    l2 = loc2.lower().strip()
    if l1 == l2:
        return 1.0
    # Check if one contains the other (city within country, etc.)
    if l1 in l2 or l2 in l1:
        return 0.8
    # Remote is universally compatible
    if "remote" in l1 or "remote" in l2:
        return 0.9
    return SequenceMatcher(None, l1, l2).ratio()


async def compute_preference_compatibility(
    candidate_location: Optional[str],
    candidate_job_type: Optional[str],
    job_location: str,
    job_employment_type: str,
) -> float:
    """
    Score based on location match (fuzzy) and job type match.
    Returns float in [0, 1].
    """
    location_score = _fuzzy_location_match(candidate_location, job_location)

    if not candidate_job_type:
        type_score = 0.5  # Neutral if no preference set
    else:
        c_type = candidate_job_type.lower().strip()
        j_type = job_employment_type.lower().strip() if job_employment_type else ""
        type_score = 1.0 if c_type == j_type else 0.0

    # Weight: location 60%, job type 40%
    combined = 0.6 * location_score + 0.4 * type_score
    return round(combined, 4)


async def rank_jobs(
    jobs_with_similarity: list[dict],
    candidate_profile: dict,
) -> list[dict]:
    """
    Apply multi-factor weighted ranking formula.

    Final Score = WEIGHT_SEMANTIC * semantic_similarity
                + WEIGHT_SKILL    * skill_compatibility
                + WEIGHT_PREFERENCE * preference_compatibility
    """
    from app.config import settings

    weight_semantic = getattr(settings, "WEIGHT_SEMANTIC", 0.60)
    weight_skill = getattr(settings, "WEIGHT_SKILL", 0.25)
    weight_pref = getattr(settings, "WEIGHT_PREFERENCE", 0.15)

    candidate_skills: list[str] = candidate_profile.get("skills", []) or []
    candidate_location: Optional[str] = candidate_profile.get("location")
    candidate_job_type: Optional[str] = candidate_profile.get("job_type_preference")

    ranked = []
    for job in jobs_with_similarity:
        # --- Semantic score from search ---
        semantic_score = float(job.get("search_score") or job.get("combined_score") or 0.0)

        # --- Skill compatibility ---
        required_skills = job.get("required_skills") or []
        if isinstance(required_skills, str):
            required_skills = [s.strip() for s in required_skills.split(",") if s.strip()]

        skill_score = await compute_skill_compatibility(candidate_skills, required_skills)

        # Determine matching and missing skills
        cand_set = {s.lower().strip() for s in candidate_skills if s}
        req_set = {s.lower().strip() for s in required_skills if s}
        matching_skills = sorted(cand_set & req_set)
        missing_skills = sorted(req_set - cand_set)
        skill_match_pct = round(len(matching_skills) / len(req_set) * 100 if req_set else 100.0, 1)

        # --- Preference compatibility ---
        pref_score = await compute_preference_compatibility(
            candidate_location=candidate_location,
            candidate_job_type=candidate_job_type,
            job_location=job.get("location", ""),
            job_employment_type=job.get("employment_type", ""),
        )

        # --- Final weighted score ---
        final_score = (
            weight_semantic * semantic_score
            + weight_skill * skill_score
            + weight_pref * pref_score
        )

        ranked.append(
            {
                **job,
                "match_score": round(final_score, 4),
                "semantic_score": round(semantic_score, 4),
                "skill_score": round(skill_score, 4),
                "preference_score": round(pref_score, 4),
                "matching_skills": matching_skills,
                "missing_skills": missing_skills,
                "skill_match_pct": skill_match_pct,
            }
        )

    ranked.sort(key=lambda j: j["match_score"], reverse=True)
    logger.info(f"Ranked {len(ranked)} jobs; top score = {ranked[0]['match_score'] if ranked else 'N/A'}")
    return ranked
