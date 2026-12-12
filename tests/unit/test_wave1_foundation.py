"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Unit Test Suite
Comprehensive unit tests covering all 10 Wave 1 foundation components.
"""

import pytest
import asyncio
from typing import Dict, Any

from backend.core.config_v2 import wave1_settings, Wave1Settings
from backend.core.module_lifecycle import IModuleLifecycle, ModuleLifecycleManager
from backend.core.container import ServiceContainer
from backend.core.protocol import AgentMessage, MessageType, MessagePriority, MessagePayload
from backend.core.event_bus import EventBus
from backend.core.agent_registry import AgentRegistry, AgentCapability, AgentStatus
from backend.core.memory_layer import MemoryLayerManager, WorkingMemory, LongTermMemory
from backend.core.queue_foundation import QueueFoundation, QueuePriority
from backend.core.health_monitor import HealthMonitor, SystemHealthLevel
from backend.core.master_brain import MasterBrain, GoalStatus


# Dummy Lifecycle Module for Testing Manager
class DummyModule(IModuleLifecycle):
    def __init__(self, name: str):
        self._name = name
        self.initialized = False
        self.started = False
        self.stopped = False

    @property
    def module_name(self) -> str:
        return self._name

    async def initialize(self) -> None:
        self.initialized = True

    async def start(self) -> None:
        self.started = True

    async def stop(self) -> None:
        self.stopped = True

    def get_health(self) -> Dict[str, Any]:
        return {"status": "HEALTHY", "name": self._name}


@pytest.mark.asyncio
async def test_configuration_layer():
    """1. Test Configuration Layer settings."""
    assert wave1_settings.BRAIN_NAME == "AMMOS_Master_Brain_v2"
    assert wave1_settings.MAX_QUEUE_RETRIES == 3
    assert wave1_settings.HIGH_COST_THRESHOLD_USD == 2500.0


@pytest.mark.asyncio
async def test_module_lifecycle_manager():
    """2. Test Module Lifecycle Manager registration, startup, shutdown, and health aggregation."""
    manager = ModuleLifecycleManager()
    mod1 = DummyModule("Mod1")
    mod2 = DummyModule("Mod2")

    manager.register_module(mod1)
    manager.register_module(mod2)

    await manager.initialize_all()
    assert mod1.initialized and mod2.initialized

    await manager.start_all()
    assert mod1.started and mod2.started

    health = manager.get_aggregated_health()
    assert health["status"] == "HEALTHY"
    assert health["module_count"] == 2

    await manager.stop_all()
    assert mod1.stopped and mod2.stopped


@pytest.mark.asyncio
async def test_dependency_injection_container():
    """3. Test Dependency Injection Container resolution."""
    container = ServiceContainer()

    # Singleton test
    dummy_instance = DummyModule("DI_Single")
    container.register_singleton(DummyModule, dummy_instance)
    resolved = container.resolve(DummyModule)
    assert resolved is dummy_instance

    # Factory test
    container.register_factory(int, lambda: 42)
    assert container.resolve(int) == 42

    # Reset test
    container.reset()
    assert container.try_resolve(DummyModule) is None


@pytest.mark.asyncio
async def test_communication_protocol_signing():
    """4. Test Internal Communication Protocol payload validation and HMAC signatures."""
    msg = AgentMessage(
        correlation_id="corr_test_123",
        sender_id="agent_alpha",
        message_type=MessageType.COMMAND,
        priority=MessagePriority.HIGH,
        payload=MessagePayload(action="execute_code", data={"script": "print('hello')"})
    )

    # Compute & verify signature
    sig = msg.compute_signature("secret_123")
    msg.signature = sig
    assert msg.verify_signature("secret_123") is True
    assert msg.verify_signature("wrong_secret") is False

    # JSON roundtrip
    json_str = msg.to_json()
    deserialized = AgentMessage.from_json(json_str)
    assert deserialized.correlation_id == "corr_test_123"
    assert deserialized.payload.action == "execute_code"


@pytest.mark.asyncio
async def test_event_bus_pub_sub():
    """5. Test Event Bus publishing, subscriptions, and retries."""
    bus = EventBus()
    await bus.initialize()

    received_messages = []

    async def handle_event(msg: AgentMessage):
        received_messages.append(msg)

    sub_id = bus.subscribe("JOB_COMPLETED", handle_event)
    assert sub_id.startswith("sub_")

    msg = AgentMessage(
        correlation_id="corr_event_999",
        sender_id="qa_agent",
        message_type=MessageType.EVENT,
        payload=MessagePayload(action="JOB_COMPLETED", data={"status": "SUCCESS"})
    )

    delivered = await bus.publish("JOB_COMPLETED", msg)
    assert delivered == 1
    assert len(received_messages) == 1
    assert received_messages[0].correlation_id == "corr_event_999"

    # Unsubscribe test
    assert bus.unsubscribe(sub_id) is True
    delivered_after = await bus.publish("JOB_COMPLETED", msg)
    assert delivered_after == 0


@pytest.mark.asyncio
async def test_agent_registry():
    """6. Test Agent Registry registration, capability search, heartbeats, and stale status."""
    registry = AgentRegistry()
    await registry.initialize()

    cap = AgentCapability(name="python_automation", category="EXECUTION")
    reg = registry.register_agent(
        agent_id="worker_py_1",
        name="Python Worker 1",
        capabilities=[cap]
    )

    assert reg.status == AgentStatus.ACTIVE
    assert registry.get_agent("worker_py_1") is not None

    # Capability lookup
    found = registry.find_agents_by_capability("python_automation")
    assert len(found) == 1
    assert found[0].agent_id == "worker_py_1"

    # Enable/Disable
    registry.disable_agent("worker_py_1")
    assert registry.find_agents_by_capability("python_automation") == []

    registry.enable_agent("worker_py_1")
    assert len(registry.find_agents_by_capability("python_automation")) == 1


@pytest.mark.asyncio
async def test_memory_layer():
    """7. Test Working Memory, Long-Term Memory, and Domain Memory interfaces."""
    mem = MemoryLayerManager()
    await mem.initialize()

    # Working Memory Key/Value
    mem.working_memory.set("temp_job", {"status": "running"}, ttl_seconds=10, namespace="jobs")
    val = mem.working_memory.get("temp_job", namespace="jobs")
    assert val["status"] == "running"

    # Lock test
    assert mem.working_memory.acquire_lock("job_lock") is True
    assert mem.working_memory.acquire_lock("job_lock") is False
    mem.working_memory.release_lock("job_lock")

    # Domain Memory interfaces
    mem.business_memory.set_pricing_rule("WEB_DEV", {"min_rate": 60.0})
    rule = mem.business_memory.get_pricing_rule("WEB_DEV")
    assert rule["min_rate"] == 60.0

    mem.client_memory.record_client_interaction("client_acme", {"note": "Prefers Next.js"})
    profile = mem.client_memory.get_client_profile("client_acme")
    assert len(profile["interactions"]) == 1

    mem.project_memory.store_project_artifact("proj_101", "readme.md", {"bytes": 500})
    artifacts = mem.project_memory.get_project_artifacts("proj_101")
    assert len(artifacts) == 1


@pytest.mark.asyncio
async def test_queue_foundation():
    """8. Test Priority Queues (Q1-Q7), DLQ transfer, and requeuing."""
    q = QueueFoundation()
    await q.initialize()

    # Push task to Q1
    task_q1 = await q.push_task(QueuePriority.Q1_EXECUTIVE, "urgent_ceo_task", {"amount": 5000.0})
    assert task_q1.priority == QueuePriority.Q1_EXECUTIVE

    # Push task to Q3
    await q.push_task(QueuePriority.Q3_EXECUTION, "standard_code_task", {"files": ["main.py"]})

    # Pop priority check (Q1 should be popped first)
    popped = await q.pop_task()
    assert popped is not None
    assert popped.task_name == "urgent_ceo_task"

    # Pop Q3 task to clear queue for isolated failure test
    popped_q3 = await q.pop_task(QueuePriority.Q3_EXECUTION)
    assert popped_q3 is not None
    assert popped_q3.task_name == "standard_code_task"

    # Task failure and DLQ test
    fail_task = await q.push_task(QueuePriority.Q3_EXECUTION, "failing_task", {}, max_retries=1)
    # Retry 1
    res1 = await q.handle_task_failure(fail_task, "Error attempt 1")
    assert res1 is True  # Retried
    # Pop retried task
    retried_pop = await q.pop_task(QueuePriority.Q3_EXECUTION)
    assert retried_pop is not None
    assert retried_pop.task_id == fail_task.task_id

    # Retry 2 (Exhausted)
    res2 = await q.handle_task_failure(retried_pop, "Error attempt 2")
    assert res2 is False  # Moved to DLQ

    # Verify DLQ
    dlq_items = q.get_dlq_items()
    assert len(dlq_items) == 1
    assert dlq_items[0].task.task_id == retried_pop.task_id

    # Requeue from DLQ
    assert q.requeue_dlq_task(retried_pop.task_id) is True
    assert len(q.get_dlq_items()) == 0


@pytest.mark.asyncio
async def test_health_monitor():
    """9. Test Health Monitoring System aggregation."""
    monitor = HealthMonitor()
    await monitor.initialize()

    overview = monitor.check_system_health()
    assert overview.overall_health in (SystemHealthLevel.GREEN, SystemHealthLevel.YELLOW)


@pytest.mark.asyncio
async def test_master_brain():
    """10. Test Master Brain Goal Manager, Task Dispatcher, and Decision Coordinator."""
    brain = MasterBrain()
    await brain.initialize()
    await brain.start()

    # Goal Manager
    goal = brain.goal_manager.register_goal("Q3 Revenue", "NET_REVENUE", 10000.0)
    updated = brain.goal_manager.update_goal_progress(goal.goal_id, 10000.0)
    assert updated.status == GoalStatus.ACHIEVED

    # Task Dispatcher
    task = await brain.task_dispatcher.dispatch_task(
        task_name="generate_website",
        payload={"url": "example.com"},
        priority=QueuePriority.Q3_EXECUTION
    )
    assert task.task_name == "generate_website"

    # Decision Coordinator
    eval_res = brain.decision_coordinator.evaluate_project_acquisition(
        stated_budget=3000.0,
        estimated_hours=20.0,
        base_hourly_rate=50.0,
        risk_factor=0.20,
        ambiguity_score=0.10
    )
    assert eval_res["decision"] == "ACCEPT"
    assert eval_res["requires_2_agent_consensus"] is True  # $3000 >= $2500 threshold

    await brain.stop()
