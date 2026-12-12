"""
YDB AI Agency OS — Capability Decision Engine (CDE) API Controller
Version: 1.0
Exposes endpoints for opportunity capability evaluation, score breakdown, decision cards, and human approval/rejection.
"""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.models.opportunity import AgencyCapabilityEvaluation
from backend.exceptions import ResourceNotFoundError
from backend.services.capability_engine_service import CapabilityEngineService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

cde_api_router = APIRouter(prefix="/agency/cde", tags=["Capability Decision Engine (CDE)"])


class HumanCDEDecisionRequest(BaseModel):
    decision: str = "APPROVE"  # APPROVE, REJECT, REVIEW, ASSIGN_HUMAN


@cde_api_router.post(
    "/{opportunity_id}/evaluate",
    status_code=status.HTTP_201_CREATED,
    summary="Evaluate Opportunity Capability (12 Criteria & Telegram Decision Card)",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT]))],
)
async def evaluate_opportunity_cde(
    opportunity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Evaluate opportunity across 12 criteria, calculate Capability Score (0-100), classify automation tier, and dispatch Telegram Decision Card."""
    service = CapabilityEngineService(db)
    evaluation = await service.evaluate_opportunity(opportunity_id=opportunity_id)
    return {
        "id": str(evaluation.id),
        "opportunity_id": str(evaluation.opportunity_id),
        "capability_score": evaluation.capability_score,
        "confidence_score": evaluation.confidence_score,
        "automation_level": evaluation.automation_level,
        "criteria_scores": evaluation.criteria_scores,
        "risk_summary": evaluation.risk_summary,
        "required_human_actions": evaluation.required_human_actions,
        "recommended_workflow": evaluation.recommended_workflow,
        "estimated_cost": evaluation.estimated_cost,
        "estimated_time_days": evaluation.estimated_time_days,
        "expected_profit": evaluation.expected_profit,
        "recommendation": evaluation.recommendation,
        "status": evaluation.status,
        "telegram_message_id": evaluation.telegram_message_id,
        "created_at": evaluation.created_at.isoformat() + "Z",
    }


@cde_api_router.get(
    "/{evaluation_id}",
    summary="Get CDE Evaluation Report",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))],
)
async def get_cde_evaluation(evaluation_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Fetch CDE evaluation report by ID."""
    stmt = select(AgencyCapabilityEvaluation).where(AgencyCapabilityEvaluation.id == evaluation_id, AgencyCapabilityEvaluation.is_deleted == False)
    result = await db.execute(stmt)
    evaluation = result.scalar_one_or_none()

    if not evaluation:
        raise ResourceNotFoundError(resource_type="AgencyCapabilityEvaluation", resource_id=evaluation_id)

    return {
        "id": str(evaluation.id),
        "opportunity_id": str(evaluation.opportunity_id),
        "capability_score": evaluation.capability_score,
        "confidence_score": evaluation.confidence_score,
        "automation_level": evaluation.automation_level,
        "criteria_scores": evaluation.criteria_scores,
        "risk_summary": evaluation.risk_summary,
        "required_human_actions": evaluation.required_human_actions,
        "recommended_workflow": evaluation.recommended_workflow,
        "estimated_cost": evaluation.estimated_cost,
        "estimated_time_days": evaluation.estimated_time_days,
        "expected_profit": evaluation.expected_profit,
        "recommendation": evaluation.recommendation,
        "status": evaluation.status,
    }


@cde_api_router.post(
    "/{evaluation_id}/decide",
    summary="Human Owner CDE Decision Gate (Approve, Reject, Review, Assign Human)",
    dependencies=[Depends(require_permissions([PermissionCode.EXEC_OVERRIDE]))],
)
async def decide_cde_evaluation(
    evaluation_id: uuid.UUID,
    body: HumanCDEDecisionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Record human owner decision on CDE evaluation."""
    service = CapabilityEngineService(db)
    evaluation = await service.record_human_cde_decision(evaluation_id=evaluation_id, decision=body.decision)
    return {
        "id": str(evaluation.id),
        "status": evaluation.status,
        "decided_at": evaluation.updated_at.isoformat() + "Z",
    }
