"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Execution API Router
FastAPI APIRouter providing complete RESTful endpoints for Autonomous Task Execution.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List

from backend.execution.models import (
    ExecutionRecord,
    ExecutionStatus,
    ExecutionType,
    ArtifactItem,
    CreateExecutionRequestSchema,
    ExecutionFilterSchema,
    PaginatedExecutionResponse
)
from backend.execution.manager import execution_manager

execution_router = APIRouter(prefix="/api/v5/executions", tags=["Wave 5 Autonomous Task Execution Engine"])


@execution_router.post(
    "/create",
    response_model=ExecutionRecord,
    status_code=status.HTTP_201_CREATED,
    summary="Create Autonomous Execution Plan"
)
async def create_execution(request: CreateExecutionRequestSchema):
    """Create an autonomous task execution record and build task DAG plan."""
    return await execution_manager.create_execution(request)


@execution_router.post(
    "/{exec_id}/start",
    response_model=ExecutionRecord,
    status_code=status.HTTP_200_OK,
    summary="Start Autonomous Task Execution"
)
async def start_execution(exec_id: str):
    """Start task execution pipeline sequentially, assigning agents and collecting artifacts."""
    record = await execution_manager.start_execution(exec_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Execution {exec_id} not found")
    return record


@execution_router.post(
    "/{exec_id}/pause",
    response_model=ExecutionRecord,
    status_code=status.HTTP_200_OK,
    summary="Pause Autonomous Task Execution"
)
async def pause_execution(exec_id: str):
    """Pause execution into WAITING_USER_ACTION status."""
    record = await execution_manager.pause_execution(exec_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Execution {exec_id} not found")
    return record


@execution_router.post(
    "/{exec_id}/resume",
    response_model=ExecutionRecord,
    status_code=status.HTTP_200_OK,
    summary="Resume Autonomous Task Execution"
)
async def resume_execution(exec_id: str):
    """Resume execution from last checkpoint."""
    record = await execution_manager.resume_execution(exec_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Execution {exec_id} not found")
    return record


@execution_router.post(
    "/{exec_id}/cancel",
    response_model=ExecutionRecord,
    status_code=status.HTTP_200_OK,
    summary="Cancel Autonomous Task Execution"
)
async def cancel_execution(exec_id: str):
    """Cancel task execution pipeline."""
    record = await execution_manager.cancel_execution(exec_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Execution {exec_id} not found")
    return record


@execution_router.get(
    "/{exec_id}/status",
    status_code=status.HTTP_200_OK,
    summary="Get Execution Status"
)
async def get_execution_status(exec_id: str):
    """Return status and progress snapshot for execution record."""
    record = execution_manager.repository.get_by_id(exec_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Execution {exec_id} not found")
    return {
        "execution_id": record.id,
        "status": record.status.value,
        "progress_percent": record.progress_percent,
        "updated_at": record.updated_at
    }


@execution_router.get(
    "/{exec_id}/progress",
    status_code=status.HTTP_200_OK,
    summary="Get Execution Progress Details"
)
async def get_execution_progress(exec_id: str):
    """Return detailed progress metrics for execution record."""
    record = execution_manager.repository.get_by_id(exec_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Execution {exec_id} not found")
    return {
        "execution_id": record.id,
        "progress_percent": record.progress_percent,
        "overall_metrics": record.overall_metrics,
        "task_statuses": [{"task_id": t.task_id, "name": t.name, "status": t.status, "progress": t.progress_percent} for t in record.plan.tasks]
    }


@execution_router.get(
    "/{exec_id}/artifacts",
    response_model=List[ArtifactItem],
    status_code=status.HTTP_200_OK,
    summary="Get Produced Output Artifacts"
)
async def get_execution_artifacts(exec_id: str):
    """Return list of produced files, folders, reports, assets, and logs."""
    record = execution_manager.repository.get_by_id(exec_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Execution {exec_id} not found")
    return record.artifacts


@execution_router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Execution Engine Health Report"
)
async def get_execution_health():
    """Return operational health snapshot for Execution Engine."""
    return execution_manager.get_health()


@execution_router.get(
    "/",
    response_model=PaginatedExecutionResponse,
    status_code=status.HTTP_200_OK,
    summary="List, Search, Filter & Paginate Executions"
)
async def list_executions(
    q: Optional[str] = Query(None, description="Search query across title, task names"),
    status_filter: Optional[ExecutionStatus] = Query(None, alias="status", description="Execution status filter"),
    execution_type: Optional[ExecutionType] = Query(None, description="Execution type filter"),
    proposal_id: Optional[str] = Query(None, description="Proposal ID filter"),
    opportunity_id: Optional[str] = Query(None, description="Opportunity ID filter"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("created_at", description="Sort field"),
    order: str = Query("desc", description="Sort order ('asc' or 'desc')")
):
    """Search, filter, sort, and paginate execution records."""
    filter_schema = ExecutionFilterSchema(
        q=q,
        status=status_filter,
        execution_type=execution_type,
        proposal_id=proposal_id,
        opportunity_id=opportunity_id
    )
    return execution_manager.repository.search_and_filter(
        filters=filter_schema,
        page=page,
        limit=limit,
        sort_by=sort_by,
        order=order
    )


@execution_router.get(
    "/{exec_id}",
    response_model=ExecutionRecord,
    status_code=status.HTTP_200_OK,
    summary="Get Execution Record Details"
)
async def get_execution_record(exec_id: str):
    """Fetch single ExecutionRecord by ID."""
    record = execution_manager.repository.get_by_id(exec_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Execution {exec_id} not found")
    return record
