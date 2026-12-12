"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Proposal API Router
FastAPI APIRouter providing complete RESTful endpoints for Proposal Generation & Approval Workflows.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List

from backend.proposal.models import (
    ProposalItem,
    ProposalStatus,
    GenerateProposalRequestSchema,
    ProposalUpdateSchema,
    ProposalFilterSchema,
    PaginatedProposalResponse
)
from backend.proposal.manager import proposal_manager

proposal_router = APIRouter(prefix="/api/v4/proposals", tags=["Wave 4 Proposal & Client Acquisition Engine"])


@proposal_router.post(
    "/generate",
    response_model=ProposalItem,
    status_code=status.HTTP_201_CREATED,
    summary="Generate 14-Section Proposal & Route to Telegram for CEO Approval"
)
async def generate_proposal(request: GenerateProposalRequestSchema):
    """Generate a complete 14-section proposal document and dispatch to Telegram CEO Command Center for approval."""
    return await proposal_manager.generate_proposal(request)


@proposal_router.get(
    "/",
    response_model=PaginatedProposalResponse,
    status_code=status.HTTP_200_OK,
    summary="List, Search, Filter & Paginate Proposals"
)
async def list_proposals(
    q: Optional[str] = Query(None, description="Search term across title, executive summary, deliverables"),
    status_filter: Optional[ProposalStatus] = Query(None, alias="status", description="Status filter"),
    client_id: Optional[str] = Query(None, description="Client ID filter"),
    opportunity_id: Optional[str] = Query(None, description="Opportunity ID filter"),
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("created_at", description="Sort field"),
    order: str = Query("desc", description="Sort order ('asc' or 'desc')")
):
    """Search, filter, sort, and paginate proposals."""
    filter_schema = ProposalFilterSchema(
        q=q,
        status=status_filter,
        client_id=client_id,
        opportunity_id=opportunity_id,
        min_price=min_price,
        max_price=max_price
    )
    return proposal_manager.repository.search_and_filter(
        filters=filter_schema,
        page=page,
        limit=limit,
        sort_by=sort_by,
        order=order
    )


@proposal_router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Proposal Engine Health Report"
)
async def get_proposal_health():
    """Return operational health snapshot for Proposal & Client Acquisition Engine."""
    return proposal_manager.get_health()


@proposal_router.get(
    "/{prop_id}",
    response_model=ProposalItem,
    status_code=status.HTTP_200_OK,
    summary="Get Proposal Details"
)
async def get_proposal(prop_id: str):
    """Fetch single Proposal record by ID."""
    item = proposal_manager.repository.get_by_id(prop_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Proposal {prop_id} not found")
    return item


@proposal_router.put(
    "/{prop_id}",
    response_model=ProposalItem,
    status_code=status.HTTP_200_OK,
    summary="Update Proposal Record"
)
async def update_proposal(prop_id: str, schema: ProposalUpdateSchema):
    """Update fields of an existing proposal."""
    updates = schema.model_dump(exclude_unset=True)
    updated = proposal_manager.repository.update(prop_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Proposal {prop_id} not found")
    return updated


@proposal_router.delete(
    "/{prop_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete Proposal Record"
)
async def delete_proposal(prop_id: str):
    """Delete Proposal record by ID."""
    deleted = proposal_manager.repository.delete(prop_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Proposal {prop_id} not found")
    return {"status": "SUCCESS", "message": f"Proposal {prop_id} deleted successfully"}


@proposal_router.post(
    "/{prop_id}/approve",
    response_model=ProposalItem,
    status_code=status.HTTP_200_OK,
    summary="Approve Proposal (CEO / Telegram Trigger)"
)
async def approve_proposal(prop_id: str):
    """Transition proposal state to APPROVED."""
    approved = await proposal_manager.approve_proposal(prop_id)
    if not approved:
        raise HTTPException(status_code=404, detail=f"Proposal {prop_id} not found")
    return approved


@proposal_router.post(
    "/{prop_id}/submit",
    response_model=ProposalItem,
    status_code=status.HTTP_200_OK,
    summary="Submit Proposal to Client"
)
async def submit_proposal(prop_id: str):
    """Transition proposal state to SUBMITTED."""
    submitted = await proposal_manager.submit_proposal(prop_id)
    if not submitted:
        raise HTTPException(status_code=404, detail=f"Proposal {prop_id} not found")
    return submitted


@proposal_router.post(
    "/{prop_id}/reject",
    response_model=ProposalItem,
    status_code=status.HTTP_200_OK,
    summary="Reject Proposal"
)
async def reject_proposal(prop_id: str):
    """Transition proposal state to REJECTED."""
    rejected = await proposal_manager.reject_proposal(prop_id)
    if not rejected:
        raise HTTPException(status_code=404, detail=f"Proposal {prop_id} not found")
    return rejected


@proposal_router.post(
    "/{prop_id}/accept",
    response_model=ProposalItem,
    status_code=status.HTTP_200_OK,
    summary="Accept Proposal (Client Decision)"
)
async def accept_proposal(prop_id: str):
    """Transition proposal state to ACCEPTED (Client Accepted)."""
    accepted = await proposal_manager.accept_proposal(prop_id)
    if not accepted:
        raise HTTPException(status_code=404, detail=f"Proposal {prop_id} not found")
    return accepted
