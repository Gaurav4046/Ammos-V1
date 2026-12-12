"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Integration Test Suite
Integration tests covering bootstrap lifecycle, cross-component messaging, and consensus workflows.
"""

import pytest
import asyncio
from backend.core.wave1_init import bootstrap_wave1, shutdown_wave1
from backend.core.container import container
from backend.core.master_brain import MasterBrain
from backend.core.event_bus import EventBus
from backend.core.agent_registry import AgentRegistry, AgentCapability
from backend.core.queue_foundation import QueueFoundation, QueuePriority
from backend.core.protocol import AgentMessage, MessageType, MessagePayload
from backend.core.health_monitor import HealthMonitor


@pytest.mark.asyncio
async def test_wave1_bootstrap_and_shutdown_lifecycle():
    """Integration Test 1: Full Wave 1 Foundation Bootstrap and Shutdown Lifecycle."""
    # Bootstrap complete Wave 1 layer
    await bootstrap_wave1()

    # Resolve core components from Dependency Injection Container
    brain = container.resolve(MasterBrain)
    bus = container.resolve(EventBus)
    registry = container.resolve(AgentRegistry)
    queue = container.resolve(QueueFoundation)
    health = container.resolve(HealthMonitor)

    assert brain._initialized and brain._running
    assert bus._initialized
    assert registry._initialized
    assert queue._initialized

    # Health check overview
    health_overview = health.check_system_health()
    assert health_overview.component_count >= 6
    assert health_overview.healthy_count == health_overview.component_count

    # Clean shutdown
    await shutdown_wave1()
    assert not brain._running


@pytest.mark.asyncio
async def test_end_to_end_event_and_task_dispatch_flow():
    """Integration Test 2: E2E flow from Master Brain dispatch -> Queue Foundation -> Event Bus -> Agent Registry."""
    await bootstrap_wave1()

    brain = container.resolve(MasterBrain)
    bus = container.resolve(EventBus)
    registry = container.resolve(AgentRegistry)
    queue = container.resolve(QueueFoundation)

    # 1. Register Execution Worker Agent
    cap = AgentCapability(name="web_development", category="EXECUTION")
    registry.register_agent("worker_web_1", "Web Dev Worker", capabilities=[cap])

    # 2. Subscribe Event Bus handler for job events
    event_logs = []

    async def on_job_dispatched(msg: AgentMessage):
        event_logs.append(msg)

    bus.subscribe("JOB_DISPATCHED", on_job_dispatched)

    # 3. Master Brain Dispatches Task
    task = await brain.task_dispatcher.dispatch_task(
        task_name="build_agency_landing",
        payload={"client": "Acme Corp", "budget": 1500.0},
        capability_required="web_development",
        priority=QueuePriority.Q3_EXECUTION
    )

    # Publish dispatch event
    event_msg = AgentMessage(
        correlation_id=task.correlation_id,
        sender_id="MasterBrain",
        message_type=MessageType.EVENT,
        payload=MessagePayload(action="JOB_DISPATCHED", data={"task_id": task.task_id})
    )
    await bus.publish("JOB_DISPATCHED", event_msg)

    # 4. Verify Task pushed to Q3
    popped_task = await queue.pop_task(QueuePriority.Q3_EXECUTION)
    assert popped_task is not None
    assert popped_task.task_id == task.task_id

    # 5. Verify Event Bus handler received event
    assert len(event_logs) == 1
    assert event_logs[0].correlation_id == task.correlation_id

    await shutdown_wave1()
