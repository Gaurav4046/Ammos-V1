"""
AI Money Machine OS (AMMOS) v2 - CEO Intelligence & Business Operating System Models & Schemas
Defines Executive Morning Briefs, Business Knowledge Graph, Financial Intelligence, Company Health Ratings,
Business Analytics, Predictive Forecasts, Master Brain Strategic Decisions, Command Center, and Learning Insights.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import enum
import uuid
from pydantic import BaseModel, Field


class StrategicCEODecisionType(str, enum.Enum):
    """13 Strategic CEO Master Brain Recommendation Types."""
    INCREASE_PRICES = "INCREASE_PRICES"
    REDUCE_PRICES = "REDUCE_PRICES"
    HIRE = "HIRE"
    OUTSOURCE = "OUTSOURCE"
    PAUSE_MARKETING = "PAUSE_MARKETING"
    INCREASE_MARKETING = "INCREASE_MARKETING"
    TARGET_DIFFERENT_NICHE = "TARGET_DIFFERENT_NICHE"
    REJECT_LOW_QUALITY_CLIENTS = "REJECT_LOW_QUALITY_CLIENTS"
    OFFER_DISCOUNTS = "OFFER_DISCOUNTS"
    LAUNCH_NEW_SERVICE = "LAUNCH_NEW_SERVICE"
    BUNDLE_SERVICES = "BUNDLE_SERVICES"
    FOCUS_RETENTION = "FOCUS_RETENTION"
    FOCUS_UPSELLS = "FOCUS_UPSELLS"


class ExecutiveMorningBrief(BaseModel):
    """Daily Executive Briefing for Agency CEO."""
    id: str = Field(default_factory=lambda: f"brf_{uuid.uuid4().hex[:12]}")
    brief_date: str = Field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    business_brief: str = Field(description="High-level narrative summary of agency state")
    revenue_summary: Dict[str, Any] = Field(default_factory=dict)
    pipeline_summary: Dict[str, Any] = Field(default_factory=dict)
    risk_summary: Dict[str, Any] = Field(default_factory=dict)
    followup_summary: Dict[str, Any] = Field(default_factory=dict)
    negotiation_summary: Dict[str, Any] = Field(default_factory=dict)
    project_summary: Dict[str, Any] = Field(default_factory=dict)
    financial_summary: Dict[str, Any] = Field(default_factory=dict)
    recommended_actions: List[Dict[str, Any]] = Field(default_factory=list)
    priority_list: List[str] = Field(default_factory=list)
    critical_alerts: List[Dict[str, Any]] = Field(default_factory=list)
    growth_opportunities: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class KnowledgeGraphNode(BaseModel):
    """Business Knowledge Graph Entity Node."""
    id: str = Field(default_factory=lambda: f"node_{uuid.uuid4().hex[:12]}")
    entity_type: str = Field(description="CLIENT, PROJECT, PROPOSAL, PAYMENT, NEGOTIATION, DELIVERY, INDUSTRY, SERVICE, SKILL, AGENT")
    entity_id: str
    name: str
    attributes: Dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class KnowledgeGraphEdge(BaseModel):
    """Business Knowledge Graph Relationship Edge."""
    id: str = Field(default_factory=lambda: f"edge_{uuid.uuid4().hex[:12]}")
    source_id: str
    target_id: str
    relationship_type: str = Field(description="HAS_PROJECT, PAID_INVOICE, USES_TECH, BELONGS_TO_INDUSTRY, EXECUTED_BY_AGENT")
    weight: float = Field(default=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class KnowledgeGraphQueryResult(BaseModel):
    """Knowledge Graph Historical Search Result."""
    query: str
    matching_nodes: List[KnowledgeGraphNode] = Field(default_factory=list)
    matching_edges: List[KnowledgeGraphEdge] = Field(default_factory=list)
    insight: str = Field(default="Historical pattern matched across previous agency deliveries.")


class FinancialIntelligenceReport(BaseModel):
    """Financial Operations & Valuation Analytics Report."""
    id: str = Field(default_factory=lambda: f"fin_{uuid.uuid4().hex[:12]}")
    cash_flow_usd: float = Field(default=45000.0)
    income_usd: float = Field(default=68000.0)
    expenses_usd: float = Field(default=23000.0)
    profit_usd: float = Field(default=45000.0)
    tax_reserve_usd: float = Field(default=9000.0, description="Estimated 20% tax reserve")
    emergency_buffer_usd: float = Field(default=15000.0)
    mrr_usd: float = Field(default=12500.0)
    arr_usd: float = Field(default=150000.0)
    monthly_burn_rate_usd: float = Field(default=18000.0)
    revenue_per_client_usd: float = Field(default=13600.0)
    revenue_per_industry: Dict[str, float] = Field(default_factory=dict)
    revenue_per_service: Dict[str, float] = Field(default_factory=dict)
    valuation_estimate_usd: float = Field(default=450000.0, description="Estimated 3x ARR ARR multiple valuation")
    financial_health_score: float = Field(default=94.5, description="0 to 100")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CompanyHealthAudit(BaseModel):
    """Company Operations & Risk Rating Audit."""
    id: str = Field(default_factory=lambda: f"hlt_{uuid.uuid4().hex[:12]}")
    capacity_percent: float = Field(default=85.0)
    utilization_percent: float = Field(default=78.0)
    overloaded_agents_count: int = Field(default=0)
    idle_agents_count: int = Field(default=1)
    project_risk_score: float = Field(default=0.12)
    delivery_risk_score: float = Field(default=0.10)
    revenue_risk_score: float = Field(default=0.08)
    client_risk_score: float = Field(default=0.15)
    operational_risk_score: float = Field(default=0.10)
    overall_company_health_score: float = Field(default=93.8)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class BusinessAnalyticsReport(BaseModel):
    """Business Analytics & Service Performance Report."""
    most_profitable_services: List[Dict[str, Any]] = Field(default_factory=list)
    least_profitable_services: List[Dict[str, Any]] = Field(default_factory=list)
    fastest_delivery_type: str = Field(default="PYTHON_AUTOMATION")
    slowest_delivery_type: str = Field(default="ENTERPRISE_WEB_APP")
    highest_conversion_source: str = Field(default="LINKEDIN_DIRECT")
    lowest_conversion_source: str = Field(default="GENERIC_JOB_BOARD")
    best_performing_industries: List[str] = Field(default_factory=lambda: ["AI & LLM Automation", "FastAPI Microservices", "SaaS Engineering"])
    client_ltv_usd: float = Field(default=18500.0)
    proposal_success_rate_percent: float = Field(default=78.5)
    negotiation_success_rate_percent: float = Field(default=82.0)
    maintenance_mrr_percent: float = Field(default=35.0)
    upsell_arr_percent: float = Field(default=28.0)


class PredictionModelResult(BaseModel):
    """Predictive Business Forecasting Result."""
    id: str = Field(default_factory=lambda: f"prd_{uuid.uuid4().hex[:12]}")
    target_metric: str = Field(description="NEXT_MONTH_REVENUE, NEXT_QUARTER_REVENUE, HIRING_NEEDS, SERVER_NEEDS")
    period: str = Field(default="NEXT_MONTH")
    predicted_value_usd: float = Field(default=75000.0)
    confidence_score: float = Field(default=0.88, description="0.0 to 1.0")
    rationale: str = Field(description="Predictive model rationale based on pipeline & MRR growth")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class StrategicCEODecisionRecord(BaseModel):
    """Strategic CEO Recommendation Record."""
    id: str = Field(default_factory=lambda: f"dec_{uuid.uuid4().hex[:12]}")
    decision_type: StrategicCEODecisionType = Field(default=StrategicCEODecisionType.INCREASE_PRICES)
    recommendation: str
    target: str
    rationale: str
    status: str = Field(default="PROPOSED", description="PROPOSED, APPROVED, EXECUTED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AutomationCommandCenterStatus(BaseModel):
    """Automation Command Center Real-Time Monitoring Status."""
    active_queues_count: int = Field(default=3)
    active_agents_count: int = Field(default=17)
    marketplace_scrapers_status: str = Field(default="HEALTHY")
    crm_sync_status: str = Field(default="HEALTHY")
    projects_in_delivery: int = Field(default=4)
    error_count: int = Field(default=0)
    warning_count: int = Field(default=1)
    background_jobs_count: int = Field(default=5)
    overall_status: str = Field(default="HEALTHY")


class LearningIntelligenceInsight(BaseModel):
    """Stored Business Learning Insight."""
    id: str = Field(default_factory=lambda: f"ins_{uuid.uuid4().hex[:12]}")
    category: str = Field(description="BUSINESS, ARCHITECTURE, PRICING, SALES, DELIVERY")
    event_trigger: str
    lesson_learned: str
    strategic_recommendations: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CEOUnifiedDashboardData(BaseModel):
    """Unified Single-Screen CEO Intelligence & Business OS Dashboard Data."""
    morning_brief: ExecutiveMorningBrief
    financial_report: FinancialIntelligenceReport
    company_health: CompanyHealthAudit
    business_analytics: BusinessAnalyticsReport
    predictions: List[PredictionModelResult] = Field(default_factory=list)
    master_brain_decisions: List[StrategicCEODecisionRecord] = Field(default_factory=list)
    command_center_status: AutomationCommandCenterStatus
    learning_insights: List[LearningIntelligenceInsight] = Field(default_factory=list)
