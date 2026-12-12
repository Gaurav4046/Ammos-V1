"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Proposal Models & Schemas
Defines Proposal approval workflow states, 14-section Proposal Document schemas, and API payload models.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field, field_validator


class ProposalStatus(str, Enum):
    """Lifecycle states for Proposal Approval Workflow."""
    DRAFT = "DRAFT"
    GENERATED = "GENERATED"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    APPROVED = "APPROVED"
    SUBMITTED = "SUBMITTED"
    NEGOTIATION = "NEGOTIATION"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"


class ProposalDocument(BaseModel):
    """Complete 14-section Proposal Output Document."""
    executive_summary: str = Field(description="High-impact executive summary of proposal offer")
    client_understanding: str = Field(description="Detailed breakdown of client objectives and pain points")
    scope: str = Field(description="Technical scope of work specification")
    deliverables: List[str] = Field(default_factory=list, description="Concrete project deliverables")
    milestones: List[Dict[str, Any]] = Field(default_factory=list, description="Project milestone schedule & payment breakdown")
    timeline: str = Field(description="Overall delivery timeline and completion target")
    pricing: Dict[str, Any] = Field(default_factory=dict, description="Pricing breakdown (base_price, discount, final_price)")
    profit: Dict[str, Any] = Field(default_factory=dict, description="Profit breakdown (estimated_cost, estimated_profit, margin_percent)")
    risk: Dict[str, Any] = Field(default_factory=dict, description="Risk assessment (risk_level, risk_score, mitigation)")
    assumptions: List[str] = Field(default_factory=list, description="Project execution assumptions")
    exclusions: List[str] = Field(default_factory=list, description="Out-of-scope project exclusions")
    questions: List[str] = Field(default_factory=list, description="Strategic questions for the client")
    terms: List[str] = Field(default_factory=list, description="Payment, delivery, and IP terms")
    call_to_action: str = Field(description="Compelling closing call to action")


class ProposalItem(BaseModel):
    """Proposal Record backing client acquisition and approval workflow."""
    id: str = Field(default_factory=lambda: f"prop_{uuid.uuid4().hex[:12]}", description="Unique Proposal UUID")
    opportunity_id: Optional[str] = Field(default=None, description="Associated Opportunity ID")
    requirement_id: Optional[str] = Field(default=None, description="Associated Requirement Analysis ID")
    client_id: str = Field(default="default_client", description="Client or account identifier")
    title: str = Field(description="Proposal title")
    document: ProposalDocument = Field(description="Complete 14-section proposal document")
    status: ProposalStatus = Field(default=ProposalStatus.DRAFT, description="Approval workflow state")
    telegram_message_id: Optional[str] = Field(default=None, description="Telegram CEO approval card message ID")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    submitted_at: Optional[str] = Field(default=None)
    approved_at: Optional[str] = Field(default=None)
    rejected_at: Optional[str] = Field(default=None)
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Execution & negotiation metadata")


class GenerateProposalRequestSchema(BaseModel):
    """API Schema requesting proposal generation."""
    opportunity_id: Optional[str] = Field(default=None, description="Opportunity ID")
    requirement_id: Optional[str] = Field(default=None, description="Requirement Analysis ID")
    client_id: Optional[str] = Field(default="client_default", description="Client identifier")
    title: Optional[str] = Field(default=None, description="Custom proposal title override")
    target_budget: Optional[float] = Field(default=None, description="Budget target hint in USD")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadata dictionary")


class ProposalUpdateSchema(BaseModel):
    """API Schema for updating an existing proposal."""
    title: Optional[str] = None
    status: Optional[ProposalStatus] = None
    metadata: Optional[Dict[str, Any]] = None


class ProposalFilterSchema(BaseModel):
    """API Schema for searching and filtering proposals."""
    q: Optional[str] = Field(default=None, description="Search term across title, summary, deliverables")
    status: Optional[ProposalStatus] = None
    client_id: Optional[str] = None
    opportunity_id: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None


class PaginatedProposalResponse(BaseModel):
    """Paginated API response schema for Proposal lists."""
    items: List[ProposalItem]
    total: int
    page: int
    limit: int
    pages: int
