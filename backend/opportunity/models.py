"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Opportunity Models & Schemas
Defines core Opportunity entities, status lifecycles, and API payload schemas.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field, field_validator


class OpportunityStatus(str, Enum):
    """Lifecycle states for an Opportunity Item."""
    DISCOVERED = "DISCOVERED"
    INGESTED = "INGESTED"
    SCORED = "SCORED"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    IN_EXECUTION = "IN_EXECUTION"
    COMPLETED = "COMPLETED"
    ARCHIVED = "ARCHIVED"


class OpportunityItem(BaseModel):
    """Complete Opportunity Entity Record supporting all 16 Wave 2 parameters."""
    id: str = Field(default_factory=lambda: f"opp_{uuid.uuid4().hex[:12]}", description="Unique Opportunity UUID")
    source: str = Field(description="Ingestion source type (e.g. RSS, API, SCRAPER, DIRECT)")
    provider: str = Field(description="Source provider name (e.g. etsy_mock, upwork_mock, gumroad_mock)")
    title: str = Field(description="Opportunity title summary")
    description: str = Field(default="", description="Detailed opportunity requirement text")
    category: str = Field(default="GENERAL", description="Domain category (e.g. WEB_DEV, COPYWRITING, GRAPHICS)")
    required_skills: List[str] = Field(default_factory=list, description="List of required technical skills")
    estimated_budget: float = Field(default=0.0, description="Stated client budget in USD")
    estimated_cost: float = Field(default=0.0, description="Calculated internal delivery cost in USD")
    estimated_profit: float = Field(default=0.0, description="Calculated net profit margin in USD")
    estimated_hours: float = Field(default=0.0, description="Calculated delivery effort in hours")
    confidence_score: float = Field(default=0.5, description="Normalized score 0.0 to 1.0 indicating fit and demand")
    risk_score: float = Field(default=0.2, description="Normalized score 0.0 to 1.0 indicating operational risk")
    priority_score: float = Field(default=50.0, description="Composite score 0.0 to 100.0 for priority queue ordering")
    status: OpportunityStatus = Field(default=OpportunityStatus.DISCOVERED, description="Current lifecycle status")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    scored_at: Optional[str] = Field(default=None, description="ISO timestamp when opportunity was last scored")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Custom provider metadata and execution logs")

    @field_validator("confidence_score", "risk_score")
    @classmethod
    def validate_normalized_scores(cls, v: float) -> float:
        return max(0.0, min(1.0, float(v)))

    @field_validator("priority_score")
    @classmethod
    def validate_priority_score(cls, v: float) -> float:
        return max(0.0, min(100.0, float(v)))


class OpportunityCreateSchema(BaseModel):
    """API Schema for creating or ingesting a new opportunity."""
    source: str = Field(default="API", description="Ingestion source type")
    provider: str = Field(default="manual_entry", description="Source provider name")
    title: str = Field(description="Opportunity title")
    description: Optional[str] = Field(default="", description="Detailed description")
    category: Optional[str] = Field(default="GENERAL", description="Domain category")
    required_skills: Optional[List[str]] = Field(default_factory=list, description="Required skills")
    estimated_budget: Optional[float] = Field(default=500.0, description="Stated budget in USD")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadata dictionary")


class OpportunityUpdateSchema(BaseModel):
    """API Schema for updating an existing opportunity."""
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    required_skills: Optional[List[str]] = None
    estimated_budget: Optional[float] = None
    status: Optional[OpportunityStatus] = None
    metadata: Optional[Dict[str, Any]] = None


class OpportunityFilterSchema(BaseModel):
    """API Schema for searching and filtering opportunities."""
    q: Optional[str] = Field(default=None, description="Search term across title, description, skills")
    category: Optional[str] = None
    provider: Optional[str] = None
    status: Optional[OpportunityStatus] = None
    min_budget: Optional[float] = None
    max_budget: Optional[float] = None
    min_priority: Optional[float] = None
    max_risk: Optional[float] = None
    required_skill: Optional[str] = None


class PaginatedOpportunityResponse(BaseModel):
    """Paginated API response schema for Opportunity lists."""
    items: List[OpportunityItem]
    total: int
    page: int
    limit: int
    pages: int
