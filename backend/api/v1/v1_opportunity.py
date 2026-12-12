"""
AMMOS V1 — Opportunity Intelligence Engine API Controller
Protected by JWT + Level 7 RBAC Permissions.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.middleware.authorization import require_permissions
from backend.models.v1_engine import OpportunityDecisionLog
from backend.opportunity.v1_engine import (
    V1NormalizedOpportunity,
    V1ScoringWeights,
    v1_opportunity_engine,
)
from backend.permissions.roles import PermissionCode

v1_opp_router = APIRouter(prefix="/v1-opportunity", tags=["V1 Opportunity Intelligence Engine"])


class DiscoverRequest(BaseModel):
    sources: Optional[List[str]] = None
    limit_per_source: int = 5


class FeedbackRequest(BaseModel):
    human_decision: str  # APPROVED, REJECTED
    actual_effort_hours: Optional[float] = None
    actual_profit_usd: Optional[float] = None
    outcome_status: Optional[str] = None  # WON, DELIVERED, LOST


@v1_opp_router.post(
    "/discover",
    summary="Discover Normalized Opportunities from Approved Sources",
)
async def discover_opportunities(
    body: DiscoverRequest = DiscoverRequest(),
    user_ctx: dict = Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT])),
):
    items = await v1_opportunity_engine.discover_from_approved_sources(
        sources=body.sources,
        limit_per_source=body.limit_per_source,
    )
    return {"count": len(items), "items": [i.model_dump() for i in items]}


@v1_opp_router.post(
    "/evaluate",
    status_code=status.HTTP_201_CREATED,
    summary="Evaluate & Persist Opportunity with Ollama AI & Configurable Weighted Scoring",
)
async def evaluate_opportunity(
    body: V1NormalizedOpportunity,
    user_ctx: dict = Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT])),
    db: AsyncSession = Depends(get_db),
):
    result = await v1_opportunity_engine.evaluate_opportunity(opp=body, db=db)
    return result.model_dump()


@v1_opp_router.get(
    "/evaluations",
    summary="List Persisted Opportunity Evaluations & Decisions",
)
async def list_evaluations(
    user_ctx: dict = Depends(require_permissions([PermissionCode.RESEARCH_READ])),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(OpportunityDecisionLog).order_by(OpportunityDecisionLog.created_at.desc())
        )
    ).scalars().all()
    return {
        "count": len(rows),
        "items": [
            {
                "id": r.id,
                "opportunity_id": r.opportunity_id,
                "title": r.title,
                "source": r.source,
                "budget_usd": r.budget_usd,
                "composite_score": r.composite_score,
                "decision": r.decision,
                "human_decision": r.human_decision,
                "outcome_status": r.outcome_status,
                "explanation": r.explanation,
                "score_breakdown": r.score_breakdown_json,
                "ai_intelligence": r.ai_intelligence_json,
            }
            for r in rows
        ],
    }


@v1_opp_router.get(
    "/weights",
    summary="Get Current Opportunity Scoring Weights",
)
async def get_scoring_weights(
    user_ctx: dict = Depends(require_permissions([PermissionCode.RESEARCH_READ])),
    db: AsyncSession = Depends(get_db),
):
    return (await v1_opportunity_engine.get_weights(db)).model_dump()


@v1_opp_router.put(
    "/weights",
    summary="Update Configurable Opportunity Scoring Weights (Admin/CEO)",
)
async def update_scoring_weights(
    body: V1ScoringWeights,
    user_ctx: dict = Depends(require_permissions([PermissionCode.ADMIN_MANAGE_USERS])),
    db: AsyncSession = Depends(get_db),
):
    try:
        updated = await v1_opportunity_engine.update_weights(
            new_weights=body, actor_email=user_ctx.get("email", "admin"), db=db
        )
        return updated.model_dump()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@v1_opp_router.post(
    "/{opportunity_id}/feedback",
    summary="Record Human Approval & Actual Project Metrics for Learning Calibration",
)
async def submit_feedback(
    opportunity_id: str,
    body: FeedbackRequest,
    user_ctx: dict = Depends(require_permissions([PermissionCode.APPROVAL_DECIDE])),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await v1_opportunity_engine.record_feedback(
            opportunity_id=opportunity_id,
            human_decision=body.human_decision,
            actor_email=user_ctx.get("email", "operator"),
            actual_effort_hours=body.actual_effort_hours,
            actual_profit_usd=body.actual_profit_usd,
            outcome_status=body.outcome_status,
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))