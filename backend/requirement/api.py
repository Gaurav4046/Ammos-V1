"""
AI Money Machine OS (AMMOS) v2 - Wave 3 Requirement API Router
FastAPI APIRouter providing complete RESTful endpoints for Requirement Intelligence.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List

from backend.requirement.models import (
    RequirementAnalysis,
    AnalyzeRequirementRequestSchema,
    RequirementUpdateSchema,
    RequirementFilterSchema,
    PaginatedRequirementResponse
)
from backend.requirement.manager import requirement_manager

requirement_router = APIRouter(prefix="/api/v3/requirements", tags=["Wave 3 Requirement Intelligence"])


@requirement_router.post(
    "/analyze",
    response_model=RequirementAnalysis,
    status_code=status.HTTP_201_CREATED,
    summary="Analyze Technical Requirement"
)
async def analyze_requirement(request: AnalyzeRequirementRequestSchema):
    """Analyze a raw requirement specification into a normalized RequirementAnalysis record."""
    return await requirement_manager.analyze_requirement(request)


@requirement_router.get(
    "/",
    response_model=PaginatedRequirementResponse,
    status_code=status.HTTP_200_OK,
    summary="List, Search, Filter & Paginate Requirements"
)
async def list_requirements(
    q: Optional[str] = Query(None, description="Search term across summary, deliverables, skills, tech stack"),
    risk_level: Optional[str] = Query(None, description="Risk level filter (LOW, MEDIUM, HIGH, CRITICAL)"),
    opportunity_id: Optional[str] = Query(None, description="Associated Opportunity ID filter"),
    max_complexity: Optional[float] = Query(None, description="Maximum complexity score"),
    min_confidence: Optional[float] = Query(None, description="Minimum confidence score"),
    required_skill: Optional[str] = Query(None, description="Required skill filter"),
    tech_stack: Optional[str] = Query(None, description="Tech stack filter"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("created_at", description="Sort field"),
    order: str = Query("desc", description="Sort order ('asc' or 'desc')")
):
    """Search, filter, sort, and paginate requirement analysis records."""
    filter_schema = RequirementFilterSchema(
        q=q,
        risk_level=risk_level,
        opportunity_id=opportunity_id,
        max_complexity=max_complexity,
        min_confidence=min_confidence,
        required_skill=required_skill,
        tech_stack=tech_stack
    )
    return requirement_manager.repository.search_and_filter(
        filters=filter_schema,
        page=page,
        limit=limit,
        sort_by=sort_by,
        order=order
    )


@requirement_router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Requirement Engine Health Report"
)
async def get_requirement_health():
    """Return operational health snapshot for Requirement Intelligence Engine."""
    return requirement_manager.get_health()


@requirement_router.get(
    "/{req_id}",
    response_model=RequirementAnalysis,
    status_code=status.HTTP_200_OK,
    summary="Get Requirement Analysis Details"
)
async def get_requirement_analysis(req_id: str):
    """Fetch single RequirementAnalysis record by ID."""
    item = requirement_manager.repository.get_by_id(req_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Requirement Analysis {req_id} not found")
    return item


@requirement_router.put(
    "/{req_id}",
    response_model=RequirementAnalysis,
    status_code=status.HTTP_200_OK,
    summary="Update Requirement Analysis Record"
)
async def update_requirement_analysis(req_id: str, schema: RequirementUpdateSchema):
    """Update fields of an existing RequirementAnalysis record."""
    updates = schema.model_dump(exclude_unset=True)
    updated = await requirement_manager.update_analysis(req_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Requirement Analysis {req_id} not found")
    return updated


@requirement_router.delete(
    "/{req_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete Requirement Analysis Record"
)
async def delete_requirement_analysis(req_id: str):
    """Delete RequirementAnalysis record by ID."""
    deleted = await requirement_manager.delete_analysis(req_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Requirement Analysis {req_id} not found")
    return {"status": "SUCCESS", "message": f"Requirement Analysis {req_id} deleted successfully"}


@requirement_router.post(
    "/{req_id}/reanalyze",
    response_model=RequirementAnalysis,
    status_code=status.HTTP_200_OK,
    summary="Re-analyze Existing Requirement Specification"
)
async def reanalyze_requirement(req_id: str):
    """Re-analyze an existing requirement analysis record."""
    reanalyzed = await requirement_manager.reanalyze_requirement(req_id)
    if not reanalyzed:
        raise HTTPException(status_code=404, detail=f"Requirement Analysis {req_id} not found")
    return reanalyzed
