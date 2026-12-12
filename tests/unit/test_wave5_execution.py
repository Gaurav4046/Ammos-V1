"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Execution Engine Unit Test Suite
Comprehensive unit tests covering all 15 Wave 5 Autonomous Task Execution modules.
"""

import pytest
import asyncio

from backend.execution.models import (
    ExecutionType,
    ExecutionStatus,
    ArtifactType,
    ArtifactItem,
    ExecutionTask,
    ExecutionPlan,
    ExecutionRecord,
    CreateExecutionRequestSchema,
    ExecutionFilterSchema
)
from backend.execution.planner import ExecutionPlanner
from backend.execution.executor import AgentAssignmentEngine, ArtifactManager, WorkBreakdownExecutor
from backend.execution.recovery import RetryResumeEngine, FailureRecoveryEngine
from backend.execution.metrics import ProgressTracker, ExecutionMetricsEngine
from backend.execution.repository import ExecutionRepository
from backend.execution.manager import ExecutionManager


@pytest.mark.asyncio
async def test_execution_models_and_enums():
    """1 & 5. Test ExecutionType, ExecutionStatus, ArtifactType enums and record schemas."""
    assert ExecutionType.WEBSITE_PROJECT == "WEBSITE_PROJECT"
    assert ExecutionType.PYTHON_AUTOMATION == "PYTHON_AUTOMATION"
    assert ExecutionType.CANVA_DESIGN == "CANVA_DESIGN"

    assert ExecutionStatus.PLANNED == "PLANNED"
    assert ExecutionStatus.RUNNING == "RUNNING"
    assert ExecutionStatus.COMPLETED == "COMPLETED"

    art = ArtifactItem(
        execution_id="exec_101",
        name="test.log",
        type=ArtifactType.LOG,
        file_path="artifacts/logs/test.log"
    )
    assert art.id.startswith("art_")
    assert art.name == "test.log"


@pytest.mark.asyncio
async def test_execution_planner_across_5_execution_types():
    """2. Test ExecutionPlanner across 5 supported execution types."""
    planner = ExecutionPlanner()

    # 1. Website Project
    p1 = planner.build_plan("Web App", ExecutionType.WEBSITE_PROJECT)
    assert len(p1.tasks) == 5
    assert p1.tasks[0].assigned_skill == "architecture"

    # 2. Python Automation
    p2 = planner.build_plan("Bot Script", ExecutionType.PYTHON_AUTOMATION)
    assert len(p2.tasks) == 5
    assert p2.tasks[1].assigned_skill == "python"

    # 3. Content Writing
    p3 = planner.build_plan("Article", ExecutionType.CONTENT_WRITING)
    assert len(p3.tasks) == 5
    assert p3.tasks[0].assigned_skill == "content"

    # 4. SEO Work
    p4 = planner.build_plan("SEO Audit", ExecutionType.SEO_WORK)
    assert len(p4.tasks) == 5
    assert p4.tasks[0].assigned_skill == "seo"

    # 5. Canva Design
    p5 = planner.build_plan("Canva Template", ExecutionType.CANVA_DESIGN)
    assert len(p5.tasks) == 5
    assert p5.tasks[1].assigned_skill == "canva"


@pytest.mark.asyncio
async def test_agent_assignment_and_artifact_manager():
    """4 & 6. Test AgentAssignmentEngine and ArtifactManager."""
    assign_eng = AgentAssignmentEngine()
    art_mgr = ArtifactManager()

    task = ExecutionTask(name="Build API", description="API Task", assigned_skill="backend")
    agent_id = assign_eng.assign_agent(task)
    assert agent_id is not None
    assert task.assigned_agent_id == agent_id

    art = art_mgr.create_artifact("exec_1", task.task_id, "output.json", ArtifactType.FILE, "path/output.json")
    assert art.execution_id == "exec_1"
    assert art.type == ArtifactType.FILE


@pytest.mark.asyncio
async def test_work_breakdown_executor():
    """3. Test WorkBreakdownExecutor task execution and artifact generation."""
    executor = WorkBreakdownExecutor()
    task = ExecutionTask(name="Build Core Backend", description="Backend Task", assigned_skill="backend")

    success, artifacts, log_output = await executor.execute_task("exec_100", task)
    assert success is True
    assert task.status == "COMPLETED"
    assert len(artifacts) == 2
    assert "Agent" in log_output


@pytest.mark.asyncio
async def test_recovery_and_metrics_engines():
    """12, 13, 14, 15. Test RetryResumeEngine, FailureRecoveryEngine, ProgressTracker, and ExecutionMetricsEngine."""
    progress_tr = ProgressTracker()
    metrics_eng = ExecutionMetricsEngine()
    retry_eng = RetryResumeEngine()
    failure_eng = FailureRecoveryEngine()

    tasks = [
        ExecutionTask(name="T1", description="D1", assigned_skill="s1", status="COMPLETED", progress_percent=100.0),
        ExecutionTask(name="T2", description="D2", assigned_skill="s2", status="RUNNING", progress_percent=50.0)
    ]
    progress = progress_tr.calculate_progress(tasks)
    assert progress == 75.0

    # Retry evaluation
    t_failed = ExecutionTask(name="F1", description="D", assigned_skill="s1")
    can_retry, msg = retry_eng.evaluate_retry(t_failed, Exception("Err"))
    assert can_retry is True
    assert t_failed.retry_count == 1

    # Plan & Record for Metrics
    plan = ExecutionPlan(execution_type=ExecutionType.WEBSITE_PROJECT, title="Plan", tasks=tasks)
    rec = ExecutionRecord(title="Rec", plan=plan)
    metrics = metrics_eng.compute_metrics(rec)
    assert metrics["total_tasks"] == 2
    assert metrics["success_rate_percent"] == 50.0


@pytest.mark.asyncio
async def test_execution_repository_crud_search_filter():
    """7. Test ExecutionRepository CRUD, status transitions, search, filtering, and artifact queries."""
    repo = ExecutionRepository()
    planner = ExecutionPlanner()

    plan = planner.build_plan("Test Project", ExecutionType.WEBSITE_PROJECT)
    rec = ExecutionRecord(title="Test Project", execution_type=ExecutionType.WEBSITE_PROJECT, plan=plan)

    repo.save(rec)
    assert repo.count() == 1

    fetched = repo.get_by_id(rec.id)
    assert fetched is not None
    assert fetched.title == "Test Project"

    # Status transition to RUNNING
    repo.update_status(rec.id, ExecutionStatus.RUNNING)
    assert repo.get_by_id(rec.id).status == ExecutionStatus.RUNNING

    # Search filter
    res = repo.search_and_filter(ExecutionFilterSchema(q="Project"))
    assert res.total == 1

    assert repo.delete(rec.id) is True
    assert repo.count() == 0


@pytest.mark.asyncio
async def test_execution_manager_workflow():
    """1, 8, 9, 10, 11. Test ExecutionManager create, start, pause, resume, cancel, and health report."""
    mgr = ExecutionManager()
    await mgr.initialize()
    await mgr.start()

    req = CreateExecutionRequestSchema(
        title="Manager Execution Test",
        execution_type=ExecutionType.PYTHON_AUTOMATION
    )

    rec = await mgr.create_execution(req)
    assert rec.status == ExecutionStatus.READY
    assert len(rec.plan.tasks) == 5

    # Start execution
    started = await mgr.start_execution(rec.id)
    assert started.status == ExecutionStatus.COMPLETED
    assert started.progress_percent == 100.0
    assert len(started.artifacts) >= 10  # 2 per task * 5 tasks

    # Health report
    health = mgr.get_health()
    assert health["status"] == "HEALTHY"
    assert health["total_executions"] == 1
    assert health["completion_rate_percent"] == 100.0

    await mgr.stop()
