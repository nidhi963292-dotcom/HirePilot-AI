from __future__ import annotations

import pytest
from app.services.agent_service import TOOL_DEFINITIONS, TOOL_REGISTRY


def test_tool_definitions_present():
    names = [t["name"] for t in TOOL_DEFINITIONS]
    assert "search_jobs" in names
    assert "get_candidate_profile" in names
    assert "rank_jobs" in names
    assert "save_job" in names
    assert "update_preferences" in names
    assert "analyze_skill_gap" in names


def test_tool_registry_mapping():
    for name in [
        "search_jobs",
        "get_candidate_profile",
        "rank_jobs",
        "save_job",
        "update_preferences",
        "analyze_skill_gap",
    ]:
        assert name in TOOL_REGISTRY
