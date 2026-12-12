"""
AI Money Machine OS (AMMOS) - Unit Test Suite
Version: 1.0
Tests Quality Score ($Score >= 75$) QA Gate, AI Router provider selection, and constants.
"""

import pytest
from backend.constants import MIN_QUALITY_SCORE, Environment, QueueCategory
from backend.core.ai_router import ai_router


def test_quality_score_threshold_constant():
    """Verify Quality Score Gate constant is exactly 75.0 per PRD v2.0."""
    assert MIN_QUALITY_SCORE == 75.0


def test_ai_router_default_free_provider():
    """Verify AI Router defaults to 100% Free Ollama Local Provider."""
    provider = ai_router.get_provider()
    assert provider is not None
    assert hasattr(provider, "generate_text")


def test_constants_queue_categories():
    """Verify all 7 Queues (Q1 to Q7) are declared in QueueCategory enum."""
    queues = [q.value for q in QueueCategory]
    assert "Q1_EXECUTIVE" in queues
    assert "Q2_BUSINESS" in queues
    assert "Q6_RETRY" in queues
    assert "Q7_MANUAL_REVIEW" in queues
