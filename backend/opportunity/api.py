"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Opportunity API Router
FastAPI APIRouter providing complete RESTful endpoints for Opportunity Management.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List

from backend.opportunity.models import (
    OpportunityItem,
    OpportunityStatus,
    OpportunityCreateSchema,
    OpportunityUpdateSchema,
    OpportunityFilterSchema,
    PaginatedOpportunityResponse
)
from backend.opportunity.manager import opportunity_manager

from backend.opportunity.universal_decision_engine import universal_decision_engine, UniversalDecisionResult

opportunity_router = APIRouter(prefix="/api/v2/opportunities", tags=["Wave 2 Opportunity Intelligence"])


@opportunity_router.post(
    "/evaluate-universal",
    response_model=UniversalDecisionResult,
    status_code=status.HTTP_200_OK,
    summary="Evaluate Opportunity via Universal Project Decision Engine V2"
)
async def evaluate_universal_opportunity(
    title: str,
    budget_usd: float = 500.0,
    description: str = "",
    category: str = "GENERAL",
    required_skills: Optional[List[str]] = None
):
    """Decompose project into capabilities, calculate AI automation %, internal costs, net profit, and synthesize V2 decision."""
    return universal_decision_engine.evaluate_project(
        title=title,
        stated_budget=budget_usd,
        description=description,
        required_skills=required_skills or [],
        category=category
    )


@opportunity_router.post(
    "/",
    response_model=OpportunityItem,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest & Score New Opportunity"
)
async def create_opportunity(schema: OpportunityCreateSchema):
    """Ingest a new business opportunity, compute scores, store in repo, and trigger Wave 1 integrations."""
    return await opportunity_manager.ingest_opportunity(schema)


@opportunity_router.get(
    "/",
    response_model=PaginatedOpportunityResponse,
    status_code=status.HTTP_200_OK,
    summary="List, Search, Filter & Paginate Opportunities"
)
async def list_opportunities(
    q: Optional[str] = Query(None, description="Search term across title, description, skills"),
    category: Optional[str] = Query(None, description="Category filter"),
    provider: Optional[str] = Query(None, description="Provider filter"),
    status_filter: Optional[OpportunityStatus] = Query(None, alias="status", description="Status filter"),
    min_budget: Optional[float] = Query(None, description="Minimum budget"),
    max_budget: Optional[float] = Query(None, description="Maximum budget"),
    min_priority: Optional[float] = Query(None, description="Minimum priority score"),
    max_risk: Optional[float] = Query(None, description="Maximum risk score"),
    required_skill: Optional[str] = Query(None, description="Required skill filter"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("priority_score", description="Sort field"),
    order: str = Query("desc", description="Sort order ('asc' or 'desc')")
):
    """Search, filter, sort, and paginate opportunities."""
    filter_schema = OpportunityFilterSchema(
        q=q,
        category=category,
        provider=provider,
        status=status_filter,
        min_budget=min_budget,
        max_budget=max_budget,
        min_priority=min_priority,
        max_risk=max_risk,
        required_skill=required_skill
    )
    return opportunity_manager.repository.search_and_filter(
        filters=filter_schema,
        page=page,
        limit=limit,
        sort_by=sort_by,
        order=order
    )


@opportunity_router.post(
    "/poll",
    response_model=List[OpportunityItem],
    status_code=status.HTTP_200_OK,
    summary="Trigger Provider Polling Cycle"
)
async def poll_opportunity_providers():
    """Trigger mock provider polling to discover and ingest new opportunities."""
    return await opportunity_manager.poll_providers()


@opportunity_router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Opportunity Engine Health Report"
)
async def get_opportunity_health():
    """Return operational health snapshot for Opportunity Intelligence Engine."""
    return opportunity_manager.get_health()


@opportunity_router.get(
    "/{opp_id}",
    response_model=OpportunityItem,
    status_code=status.HTTP_200_OK,
    summary="Get Opportunity Details"
)
async def get_opportunity(opp_id: str):
    """Fetch single opportunity record by ID."""
    item = opportunity_manager.repository.get_by_id(opp_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Opportunity {opp_id} not found")
    return item


@opportunity_router.put(
    "/{opp_id}",
    response_model=OpportunityItem,
    status_code=status.HTTP_200_OK,
    summary="Update Opportunity Record"
)
async def update_opportunity(opp_id: str, schema: OpportunityUpdateSchema):
    """Update fields of an existing opportunity."""
    updates = schema.model_dump(exclude_unset=True)
    updated = opportunity_manager.repository.update(opp_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Opportunity {opp_id} not found")
    return updated


@opportunity_router.delete(
    "/{opp_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete Opportunity Record"
)
async def delete_opportunity(opp_id: str):
    """Delete opportunity record by ID."""
    deleted = opportunity_manager.repository.delete(opp_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Opportunity {opp_id} not found")
    return {"status": "SUCCESS", "message": f"Opportunity {opp_id} deleted successfully"}


@opportunity_router.post(
    "/{opp_id}/transition",
    response_model=OpportunityItem,
    status_code=status.HTTP_200_OK,
    summary="Transition Opportunity Lifecycle Status"
)
async def transition_opportunity_status(opp_id: str, new_status: OpportunityStatus):
    """Transition status of an opportunity and publish event."""
    updated = await opportunity_manager.transition_status(opp_id, new_status)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Opportunity {opp_id} not found")
    return updated
