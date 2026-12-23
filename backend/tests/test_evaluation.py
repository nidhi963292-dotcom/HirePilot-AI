from __future__ import annotations

import pytest
from app.services.evaluation_service import ndcg_at_k, precision_at_k, recall_at_k


def test_precision_at_k():
    relevant = ["doc1", "doc2", "doc3"]
    retrieved = ["doc1", "doc4", "doc2", "doc5", "doc6"]

    # Top 3: doc1, doc4, doc2 -> 2 hits out of 3
    assert precision_at_k(relevant, retrieved, 3) == round(2 / 3, 4)
    # Top 1: doc1 -> 1 hit out of 1
    assert precision_at_k(relevant, retrieved, 1) == 1.0
    # Empty
    assert precision_at_k([], retrieved, 5) == 0.0


def test_recall_at_k():
    relevant = ["doc1", "doc2", "doc3"]
    retrieved = ["doc1", "doc4", "doc2", "doc5", "doc6"]

    # Top 3 retrieves doc1 and doc2 -> 2 out of 3 relevant items
    assert recall_at_k(relevant, retrieved, 3) == round(2 / 3, 4)
    # Top 10 retrieves all available
    assert recall_at_k(relevant, retrieved, 5) == round(2 / 3, 4)


def test_ndcg_at_k():
    relevant = ["doc1", "doc2"]
    # Perfect ranking: doc1 and doc2 in positions 0 and 1
    perfect = ["doc1", "doc2", "doc3", "doc4"]
    assert ndcg_at_k(relevant, perfect, 2) == 1.0

    # Suboptimal ranking
    suboptimal = ["doc3", "doc1", "doc2"]
    score = ndcg_at_k(relevant, suboptimal, 3)
    assert 0.0 < score < 1.0
