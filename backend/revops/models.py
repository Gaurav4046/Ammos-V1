"""
AI Money Machine OS (AMMOS) v2 - Revenue Operations Layer Models & Schemas
Defines metrics, CRM ClientRecords, Client Lifecycle Stages, Timelines, FollowupTasks,
MaintenanceContracts, UpsellSignals, NegotiationHistory, BusinessDecisions, and Executive Reports.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import enum
import uuid
from pydantic import BaseModel, Field


class ClientLifecycleStage(str, enum.Enum):
    """14-Stage Complete Enterprise Client Lifecycle."""
    LEAD = "LEAD"
    PROSPECT = "PROSPECT"
    QUALIFIED = "QUALIFIED"
    PROPOSAL = "PROPOSAL"
    NEGOTIATION = "NEGOTIATION"
    WON = "WON"
    ONBOARDING = "ONBOARDING"
    ACTIVE = "ACTIVE"
    MAINTENANCE = "MAINTENANCE"
    UPSELL = "UPSELL"
    RENEWAL = "RENEWAL"
    CLOSED = "CLOSED"
    LOST = "LOST"
    DORMANT = "DORMANT"


class DecisionOutcome(str, enum.Enum):
    """Business Decision Matrix Outcomes."""
    ACCEPT = "ACCEPT"
    REJECT = "REJECT"
    NEGOTIATE = "NEGOTIATE"
    UPSELL = "UPSELL"
    DISCOUNT = "DISCOUNT"
    DELAY = "DELAY"
    OUTSOURCE = "OUTSOURCE"
    ESCALATE = "ESCALATE"


class RevenueDashboardMetrics(BaseModel):
    """Executive Revenue Dashboard Metrics."""
    new_opportunities: int = Field(default=0, description="Total ingested opportunities")
    qualified_opportunities: int = Field(default=0, description="Opportunities meeting priority threshold")
    proposal_waiting: int = Field(default=0, description="Proposals waiting CEO/Client approval")
    proposal_accepted: int = Field(default=0, description="Proposals approved & accepted")
    running_projects: int = Field(default=0, description="Active running execution projects")
    completed_projects: int = Field(default=0, description="Successfully completed execution projects")
    total_revenue: float = Field(default=0.0, description="Total billed gross revenue in USD")
    expected_revenue: float = Field(default=0.0, description="Expected pipeline revenue in USD")
    mrr_usd: float = Field(default=0.0, description="Monthly Recurring Revenue in USD")
    arr_usd: float = Field(default=0.0, description="Annual Recurring Revenue in USD")
    pipeline_value_usd: float = Field(default=0.0, description="Total weighted pipeline value in USD")
    total_profit: float = Field(default=0.0, description="Total calculated net profit in USD")
    average_profit_margin_percent: float = Field(default=0.0, description="Average net profit margin percentage")
    conversion_rate_percent: float = Field(default=0.0, description="Pipeline conversion rate percentage")
    win_rate_percent: float = Field(default=0.0, description="Proposal win rate percentage")
    avg_project_value: float = Field(default=0.0, description="Average deal size in USD")
    customer_lifetime_value_usd: float = Field(default=0.0, description="Average Client Lifetime Value in USD")


class ClientRecord(BaseModel):
    """CRM Client Profile Record."""
    client_id: str = Field(default_factory=lambda: f"cli_{uuid.uuid4().hex[:12]}")
    name: str = Field(description="Client contact name")
    company: str = Field(default="Independent Client", description="Client company name")
    email: str = Field(default="", description="Client contact email")
    phone: str = Field(default="", description="Client contact phone number")
    status: ClientLifecycleStage = Field(default=ClientLifecycleStage.LEAD, description="Current 14-stage lifecycle status")
    timeline: List[Dict[str, Any]] = Field(default_factory=list, description="Chronological client event stream")
    conversations: List[Dict[str, Any]] = Field(default_factory=list, description="Client communication history")
    projects: List[str] = Field(default_factory=list, description="List of associated project IDs")
    revenue: float = Field(default=0.0, description="Total client lifetime billing in USD")
    followups: List[Dict[str, Any]] = Field(default_factory=list, description="Scheduled follow-up reminders")
    risk: float = Field(default=0.2, description="Client risk rating (0.0 to 1.0)")
    priority: float = Field(default=50.0, description="Client priority score (0.0 to 100.0)")
    notes: str = Field(default="", description="Internal client account notes")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ClientTimelineItem(BaseModel):
    """Searchable Client Timeline Interaction Audit Event."""
    id: str = Field(default_factory=lambda: f"evt_{uuid.uuid4().hex[:12]}")
    client_id: str
    deal_id: Optional[str] = None
    event_type: str = Field(description="INTERACTION, PROPOSAL, DELIVERY, INVOICE, FOLLOWUP, NOTE, ATTACHMENT")
    description: str = Field(description="Detailed event description")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Custom searchable event metadata")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    created_by: str = Field(default="SYSTEM")


class FollowupTask(BaseModel):
    """Follow-up Touchpoint Schedule Task."""
    id: str = Field(default_factory=lambda: f"fol_{uuid.uuid4().hex[:12]}")
    client_id: str
    deal_id: Optional[str] = None
    title: str = Field(default="Client Touchpoint Followup")
    priority: str = Field(default="MEDIUM", description="LOW, MEDIUM, HIGH, URGENT")
    status: str = Field(default="PENDING", description="PENDING, COMPLETED, OVERDUE, CANCELLED")
    scheduled_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    reminder_at: Optional[str] = None
    escalated: bool = False
    escalation_level: int = 0
    next_action: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MaintenanceContractRecord(BaseModel):
    """Annual Maintenance Contract (AMC) & Support Contract Record."""
    id: str = Field(default_factory=lambda: f"amc_{uuid.uuid4().hex[:12]}")
    client_id: str
    deal_id: Optional[str] = None
    contract_type: str = Field(default="ANNUAL_MAINTENANCE", description="ANNUAL_MAINTENANCE, SUPPORT_TIER_1, SLA_RETAINER")
    start_date: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    end_date: str = Field(description="Contract expiration ISO date string")
    annual_value_usd: float = Field(default=0.0, description="Annual contract value in USD")
    support_tier: str = Field(default="STANDARD", description="BASIC, STANDARD, PREMIUM, PLATINUM_SLA")
    auto_renew: bool = True
    status: str = Field(default="ACTIVE", description="ACTIVE, EXPIRING_SOON, RENEWED, EXPIRED, CANCELLED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class UpsellSignalRecord(BaseModel):
    """Automated Upsell Opportunity Signal."""
    id: str = Field(default_factory=lambda: f"ups_{uuid.uuid4().hex[:12]}")
    client_id: str
    signal_type: str = Field(description="USAGE_LIMIT_REACHED, FEATURE_EXPANSION, RETENTION_MILESTONE, AMC_RENEWAL")
    recommended_offering: str = Field(description="Recommended upsell package or service tier")
    estimated_revenue_impact_usd: float = Field(default=0.0, description="Estimated incremental ARR/MRR impact")
    confidence_score: float = Field(default=0.8, description="Model prediction confidence (0.0 to 1.0)")
    status: str = Field(default="DETECTED", description="DETECTED, PROPOSAL_GENERATED, ACCEPTED, DECLINED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class NegotiationRecord(BaseModel):
    """Deal Negotiation History & Strategy Record."""
    id: str = Field(default_factory=lambda: f"neg_{uuid.uuid4().hex[:12]}")
    deal_id: str
    client_id: str
    offer_type: str = Field(description="INITIAL_PROPOSAL, CLIENT_COUNTER, AGENCY_COUNTER, FINAL_OFFER")
    amount_usd: float = Field(description="Proposed price amount in USD")
    terms: str = Field(default="", description="Payment terms or scope modifications")
    counter_offer_amount_usd: Optional[float] = None
    acceptance_probability: float = Field(default=0.5, description="Estimated deal win probability (0.0 to 1.0)")
    strategy_notes: str = Field(default="", description="Recommended negotiation strategy notes")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class BusinessDecisionRecord(BaseModel):
    """Automated Business Decision Matrix Record."""
    id: str = Field(default_factory=lambda: f"dec_{uuid.uuid4().hex[:12]}")
    opportunity_id: Optional[str] = None
    deal_id: Optional[str] = None
    client_id: Optional[str] = None
    decision: DecisionOutcome = Field(description="Recommended business decision")
    profit_impact_usd: float = Field(default=0.0, description="Estimated net profit impact in USD")
    risk_score: float = Field(default=0.0, description="Risk assessment rating (0.0 to 1.0)")
    capacity_usage_percent: float = Field(default=0.0, description="Team/agency execution capacity consumption")
    client_score: float = Field(default=50.0, description="Historical client reliability score")
    rationale: str = Field(description="Detailed business rationale supporting decision")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ActionCardRecord(BaseModel):
    """Human Action Center Action Card Record."""
    id: str = Field(default_factory=lambda: f"card_{uuid.uuid4().hex[:12]}")
    platform: str = Field(description="Target platform name")
    url: str = Field(description="Target URL")
    fields: Dict[str, str] = Field(default_factory=dict)
    proposal: str = Field(description="Proposal document text")
    message: str = Field(description="Client intro message")
    checklist: List[str] = Field(default_factory=list)
    copy_button_ready_text: str = Field(description="Formatted copy text")
    expected_result: str = Field(description="Expected business outcome")
    status: str = Field(default="PENDING", description="PENDING, DONE, EXPIRED, CANCELLED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: Optional[str] = None


class DailyBriefReport(BaseModel):
    """Daily Executive Startup Brief Report."""
    date: str = Field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    todays_opportunities: List[Dict[str, Any]] = Field(default_factory=list)
    todays_followups: List[Dict[str, Any]] = Field(default_factory=list)
    todays_deadlines: List[Dict[str, Any]] = Field(default_factory=list)
    revenue_summary: Dict[str, float] = Field(default_factory=dict)
    running_projects: List[Dict[str, Any]] = Field(default_factory=list)
    high_priority_clients: List[Dict[str, Any]] = Field(default_factory=list)


class WeeklyReport(BaseModel):
    """Weekly Performance Executive Summary Report."""
    week: str = Field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-W%U"))
    deals_closed: int = 0
    total_revenue_usd: float = 0.0
    win_rate_percent: float = 0.0
    avg_margin_percent: float = 0.0
    top_performing_categories: List[str] = Field(default_factory=list)


class MonthlyAnalytics(BaseModel):
    """Monthly Financial & Revenue Operations Analytics."""
    month: str = Field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m"))
    gross_revenue_usd: float = 0.0
    net_profit_usd: float = 0.0
    average_profit_margin_percent: float = 0.0
    customer_acquisition_cost_usd: float = 0.0
    lifetime_value_usd: float = 0.0
    revenue_forecast_next_month_usd: float = 0.0
