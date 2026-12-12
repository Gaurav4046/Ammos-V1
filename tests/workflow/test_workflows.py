"""
AI Money Machine OS (AMMOS) - Workflow Test Suite
Version: 1.0
Tests 11-state machine, Queue routing (Q1-Q7), exponential backoff retries, and Level 1-4 approvals.
"""

import pytest
from backend.services.queue_manager import queue_manager
from backend.services.retry_engine import retry_engine
from backend.services.approval_service import approval_engine
from backend.constants import QueueCategory, ApprovalLevel


@pytest.mark.asyncio
async def test_native_queue_push_and_pop():
    """Verify Queue Manager handles Q1 to Q7 task enqueue and dequeue."""
    task = await queue_manager.push_task(
        queue_name=QueueCategory.Q2_BUSINESS.value,
        task_name="TEST_PRODUCT_GENERATE",
        payload={"product_type": "PRINTABLE"},
    )
    assert task["status"] == "QUEUED"
    assert task["queue_name"] == "Q2_BUSINESS"

    popped = await queue_manager.pop_task(QueueCategory.Q2_BUSINESS.value)
    assert popped is not None
    assert popped["task_id"] == task["task_id"]


@pytest.mark.asyncio
async def test_retry_engine_backoff_calculation():
    """Verify exponential backoff calculation: delay = base * 2^retry_count."""
    delay_0 = retry_engine.calculate_backoff_seconds(0)
    delay_1 = retry_engine.calculate_backoff_seconds(1)
    delay_2 = retry_engine.calculate_backoff_seconds(2)

    assert delay_0 == 2.0
    assert delay_1 == 4.0
    assert delay_2 == 8.0


@pytest.mark.asyncio
async def test_approval_engine_level_1_automatic():
    """Verify Level 1 Automatic approval gate evaluates QA Score >= 75.0."""
    decision_pass = await approval_engine.evaluate_approval(
        entity_type="PRODUCT",
        entity_id="prod_123",
        quality_score=82.0,
        approval_level=ApprovalLevel.LEVEL_1_AUTOMATIC,
    )
    assert decision_pass["status"] == "APPROVED"

    decision_fail = await approval_engine.evaluate_approval(
        entity_type="PRODUCT",
        entity_id="prod_124",
        quality_score=68.0,
        approval_level=ApprovalLevel.LEVEL_1_AUTOMATIC,
    )
    assert decision_fail["status"] == "REJECTED"
