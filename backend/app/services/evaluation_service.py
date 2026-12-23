"""
Evaluation Service
Retrieval and extraction quality metrics: P@K, R@K, NDCG@K.
"""

import logging
import math
from datetime import datetime, timezone
from typing import Optional

import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Pure metric functions
# ---------------------------------------------------------------------------

def precision_at_k(relevant: list[str], retrieved: list[str], k: int) -> float:
    """P@K: fraction of top-k retrieved results that are relevant."""
    if k <= 0 or not retrieved:
        return 0.0
    top_k = retrieved[:k]
    relevant_set = set(relevant)
    hits = sum(1 for doc_id in top_k if doc_id in relevant_set)
    return round(hits / k, 4)


def recall_at_k(relevant: list[str], retrieved: list[str], k: int) -> float:
    """R@K: fraction of all relevant items that appear in top-k."""
    if not relevant or k <= 0:
        return 0.0
    top_k = retrieved[:k]
    relevant_set = set(relevant)
    hits = sum(1 for doc_id in top_k if doc_id in relevant_set)
    return round(hits / len(relevant_set), 4)


def ndcg_at_k(relevant: list[str], retrieved: list[str], k: int) -> float:
    """NDCG@K: normalized discounted cumulative gain."""
    if k <= 0 or not retrieved or not relevant:
        return 0.0

    relevant_set = set(relevant)
    top_k = retrieved[:k]

    # DCG
    dcg = sum(
        1.0 / math.log2(i + 2)
        for i, doc_id in enumerate(top_k)
        if doc_id in relevant_set
    )

    # Ideal DCG: all relevant docs placed at top
    ideal_hits = min(len(relevant_set), k)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(ideal_hits))

    return round(dcg / idcg, 4) if idcg > 0 else 0.0


# ---------------------------------------------------------------------------
# Test datasets
# ---------------------------------------------------------------------------

# Small hardcoded retrieval test set: (query_text, [relevant_job_external_ids])
RETRIEVAL_TEST_SET = [
    ("Python backend engineer Django REST", ["python-backend-01", "django-dev-02", "fullstack-python-03"]),
    ("React frontend developer TypeScript", ["react-ts-01", "frontend-react-02"]),
    ("machine learning data scientist", ["ml-engineer-01", "data-scientist-02", "ai-researcher-03"]),
    ("DevOps AWS Kubernetes infrastructure", ["devops-aws-01", "k8s-engineer-02"]),
    ("product manager roadmap agile", ["pm-01", "product-lead-02"]),
]

# Small hardcoded extraction test for resume parser accuracy
EXTRACTION_TEST_SET = [
    {
        "id": "sample-1",
        "text": "John Doe\njohn@example.com\nPython, FastAPI, PostgreSQL\nSoftware Engineer at Acme Corp (2021-2023)",
        "expected_fields": {"name", "email", "skills", "experience"},
    },
    {
        "id": "sample-2",
        "text": "Jane Smith\njane.smith@email.com\n+1-555-0100\nB.S. Computer Science, MIT 2020\nSkills: React, TypeScript, Node.js",
        "expected_fields": {"name", "email", "phone", "education", "skills"},
    },
    {
        "id": "sample-3",
        "text": "Alex Lee\nalex@dev.io\nProjects: HirePilot (FastAPI, React), DataPipeline (Python, Spark)\nCertifications: AWS Solutions Architect",
        "expected_fields": {"name", "email", "projects", "certifications"},
    },
]


# ---------------------------------------------------------------------------
# Evaluation runners
# ---------------------------------------------------------------------------

async def run_retrieval_evaluation(db: AsyncSession) -> dict:
    """
    Run retrieval evaluation against hardcoded test set.
    Uses hybrid search to retrieve results and computes P@5, R@10, NDCG@10.
    """
    from app.services.embedding_service import EmbeddingService
    from app.services.vector_search import hybrid_search

    p_at_5_scores = []
    r_at_10_scores = []
    ndcg_at_10_scores = []

    for query_text, relevant_ids in RETRIEVAL_TEST_SET:
        try:
            query_embedding = await EmbeddingService.embed_text(query_text)
            results = await hybrid_search(
                db=db,
                query=query_text,
                query_embedding=query_embedding,
                limit=10,
            )
            retrieved_ids = [r.get("external_id", r.get("id", "")) for r in results]

            p_at_5_scores.append(precision_at_k(relevant_ids, retrieved_ids, 5))
            r_at_10_scores.append(recall_at_k(relevant_ids, retrieved_ids, 10))
            ndcg_at_10_scores.append(ndcg_at_k(relevant_ids, retrieved_ids, 10))

        except Exception as e:
            logger.error(f"Retrieval eval failed for query '{query_text}': {e}")
            p_at_5_scores.append(0.0)
            r_at_10_scores.append(0.0)
            ndcg_at_10_scores.append(0.0)

    metrics = {
        "precision_at_5": round(float(np.mean(p_at_5_scores)), 4),
        "recall_at_10": round(float(np.mean(r_at_10_scores)), 4),
        "ndcg_at_10": round(float(np.mean(ndcg_at_10_scores)), 4),
        "num_queries": len(RETRIEVAL_TEST_SET),
    }

    # Persist to DB
    try:
        from app.models.evaluation import EvaluationResult

        record = EvaluationResult(
            eval_type="retrieval",
            metrics=metrics,
            run_at=datetime.now(timezone.utc),
        )
        db.add(record)
        await db.commit()
        logger.info(f"Retrieval eval saved: {metrics}")
    except Exception as e:
        logger.error(f"Could not save retrieval eval results: {e}")

    return metrics


async def run_extraction_evaluation() -> dict:
    """
    Validate resume extraction against labelled test samples.
    Returns field_accuracy, missing_field_rate, json_validity_rate.
    """
    from app.services.resume_parser import parse_resume_with_llm

    valid_json_count = 0
    field_hits = 0
    field_total = 0
    missing_field_count = 0

    for sample in EXTRACTION_TEST_SET:
        try:
            result = await parse_resume_with_llm(sample["text"])
            result_dict = result.model_dump()
            valid_json_count += 1

            for field in sample["expected_fields"]:
                field_total += 1
                val = result_dict.get(field)
                if val:  # Non-None and non-empty
                    field_hits += 1
                else:
                    missing_field_count += 1

        except Exception as e:
            logger.error(f"Extraction eval failed for sample {sample['id']}: {e}")
            field_total += len(sample["expected_fields"])
            missing_field_count += len(sample["expected_fields"])

    n = len(EXTRACTION_TEST_SET)
    metrics = {
        "field_accuracy": round(field_hits / field_total, 4) if field_total else 0.0,
        "missing_field_rate": round(missing_field_count / field_total, 4) if field_total else 1.0,
        "json_validity_rate": round(valid_json_count / n, 4) if n else 0.0,
        "num_samples": n,
    }

    logger.info(f"Extraction eval results: {metrics}")
    return metrics


async def get_latest_metrics(db: AsyncSession) -> dict:
    """Return most recent metrics for each eval_type."""
    from app.models.evaluation import EvaluationResult
    from sqlalchemy import select

    latest: dict = {}
    for eval_type in ("retrieval", "extraction"):
        try:
            result = await db.execute(
                select(EvaluationResult)
                .where(EvaluationResult.eval_type == eval_type)
                .order_by(EvaluationResult.run_at.desc())
                .limit(1)
            )
            record = result.scalar_one_or_none()
            if record:
                latest[eval_type] = {
                    "metrics": record.metrics,
                    "run_at": record.run_at.isoformat() if record.run_at else None,
                }
        except Exception as e:
            logger.error(f"Could not fetch latest {eval_type} metrics: {e}")

    return latest
