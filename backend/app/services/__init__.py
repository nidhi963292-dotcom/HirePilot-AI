"""HirePilot AI Services Layer"""

from app.services.resume_parser import parse_resume, extract_text_from_pdf, parse_resume_with_llm
from app.services.embedding_service import EmbeddingService
from app.services.vector_search import semantic_search, keyword_search, hybrid_search
from app.services.job_matching import match_jobs_for_candidate
from app.services.ranking_service import rank_jobs, compute_skill_compatibility, compute_preference_compatibility
from app.services.llm_service import LLMService
from app.services.agent_service import AgentService
from app.services.memory_service import MemoryService
from app.services.evaluation_service import (
    precision_at_k,
    recall_at_k,
    ndcg_at_k,
    run_retrieval_evaluation,
    run_extraction_evaluation,
    get_latest_metrics,
)

__all__ = [
    "parse_resume",
    "extract_text_from_pdf",
    "parse_resume_with_llm",
    "EmbeddingService",
    "semantic_search",
    "keyword_search",
    "hybrid_search",
    "match_jobs_for_candidate",
    "rank_jobs",
    "compute_skill_compatibility",
    "compute_preference_compatibility",
    "LLMService",
    "AgentService",
    "MemoryService",
    "precision_at_k",
    "recall_at_k",
    "ndcg_at_k",
    "run_retrieval_evaluation",
    "run_extraction_evaluation",
    "get_latest_metrics",
]
