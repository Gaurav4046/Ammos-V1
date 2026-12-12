"""
AMMOS V1 — Multi-Agent Execution & Registry API Controller
Protected by JWT + Level 7 RBAC Permissions.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.v1_agents import v1_agent_orchestrator
from backend.database import get_db
from backend.middleware.authorization import require_permissions
from backend.models.v1_engine import AgentExecutionRecord
from backend.opportunity.v1_engine import V1NormalizedOpportunity
from backend.permissions.roles import PermissionCode

v1_agents_router = APIRouter(prefix="/agents", tags=["V1 Multi-Agent Execution"])


class RunPipelineRequest(BaseModel):
    opportunity: V1NormalizedOpportunity
    human_approved_opportunity: bool = False
    human_approved_delivery: bool = False
    workflow_run_id: Optional[str] = None


@v1_agents_router.get(
    "/registry",
    summary="List Registered V1 Agents & Capabilities",
)
async def get_registered_agents(
    user_ctx: dict = Depends(require_permissions([PermissionCode.WORKFLOW_READ])),
):
    return {"agents": v1_agent_orchestrator.list_registered_agents()}


@v1_agents_router.post(
    "/pipeline/run",
    status_code=status.HTTP_201_CREATED,
    summary="Run V1 Multi-Agent Fulfillment Pipeline (Stages 3-8) after Human Approval",
)
async def run_agent_pipeline(
    body: RunPipelineRequest,
    user_ctx: dict = Depends(require_permissions([PermissionCode.WORKFLOW_TRIGGER])),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await v1_agent_orchestrator.run_fulfillment_pipeline(
            opportunity=body.opportunity,
            human_approved_opportunity=body.human_approved_opportunity,
            human_approved_delivery=body.human_approved_delivery,
            actor_email=user_ctx.get("email", "operator"),
            workflow_run_id=body.workflow_run_id,
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@v1_agents_router.get(
    "/executions/{workflow_run_id}",
    summary="Get Persisted Multi-Agent Audit Trail for Workflow Run",
)
async def get_agent_execution_audit(
    workflow_run_id: str,
    user_ctx: dict = Depends(require_permissions([PermissionCode.WORKFLOW_READ])),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(AgentExecutionRecord)
            .where(AgentExecutionRecord.workflow_run_id == workflow_run_id)
            .order_by(AgentExecutionRecord.stage_order.asc())
        )
    ).scalars().all()
    return {
        "workflow_run_id": workflow_run_id,
        "count": len(rows),
        "stages": [
            {
                "id": r.id,
                "stage_order": r.stage_order,
                "agent_id": r.agent_id,
                "agent_role": r.agent_role,
                "status": r.status,
                "attempts": r.attempts,
                "requires_human_approval": r.requires_human_approval,
                "human_approved": r.human_approved,
                "approved_by": r.approved_by,
                "output": r.output_payload_json,
            }
            for r in rows
        ],
    }