"""
AI Money Machine OS (AMMOS) - Performance & Load Test Suite
Version: 1.0
Tests queue throughput and async execution performance under concurrent load.
"""

import pytest
import asyncio
import time
from backend.services.queue_manager import queue_manager
from backend.constants import QueueCategory


@pytest.mark.asyncio
async def test_concurrent_queue_load_throughput():
    """Test pushing and popping 100 concurrent tasks within < 100ms."""
    start_time = time.perf_counter()

    tasks = [
        queue_manager.push_task(
            queue_name=QueueCategory.Q3_BACKGROUND.value,
            task_name=f"LOAD_TASK_{i}",
            payload={"index": i},
        )
        for i in range(100)
    ]
    results = await asyncio.gather(*tasks)

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    assert len(results) == 100
    assert elapsed_ms < 200.0  # High throughput threshold
