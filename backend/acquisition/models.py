"""
AI Money Machine OS (AMMOS) v2 - Client Acquisition Intelligence Models & Schemas
Defines 15 Client Archetypes, Market Trends, Opportunity Intelligence 2.0 (13 Score Dimensions),
Competitor Pricing Analysis, Outreach Strategies, Proposal Psychology, Win Predictions, and Learning Logs.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import enum
import uuid
from pydantic import BaseModel, Field


class ClientArchetype(str, enum.Enum):
    """15 Client Personas & Archetypes Taxonomy."""
    STARTUP_FOUNDER = "STARTUP_FOUNDER"
    AGENCY_OWNER = "AGENCY_OWNER"
    ENTERPRISE_EXECUTIVE = "ENTERPRISE_EXECUTIVE"
    LOCAL_BUSINESS = "LOCAL_BUSINESS"
    HEALTHCARE_DOCTOR = "HEALTHCARE_DOCTOR"
    LEGAL_PRACTICE = "LEGAL_PRACTICE"
    ECOMMERCE_MERCHANT = "ECOMMERCE_MERCHANT"
    COACH_CREATOR = "COACH_CREATOR"
    EDUCATION_INSTITUTION = "EDUCATION_INSTITUTION"
    GOVT_CONTRACTOR = "GOVT_CONTRACTOR"
    NGO_NONPROFIT = "NGO_NONPROFIT"
    RESTAURANT_OWNER = "RESTAURANT_OWNER"
    GYM_FITNESS = "GYM_FITNESS"
    MANUFACTURER = "MANUFACTURER"
    INDEPENDENT_CREATOR = "INDEPENDENT_CREATOR"


class OutreachChannel(str, enum.Enum):
    """Multi-Channel Outreach Protocol."""
    EMAIL = "EMAIL"
    LINKEDIN = "LINKEDIN"
    WHATSAPP = "WHATSAPP"
    WEB_FORM = "WEB_FORM"
    TELEGRAM = "TELEGRAM"
    COLD_OUTREACH = "COLD_OUTREACH"
    ACTION_CARD = "ACTION_CARD"


class CEOAcquisitionDecision(str, enum.Enum):
    """CEO-Level Strategic Acquisition Decisions."""
    BID = "BID"
    DONT_BID = "DONT_BID"
    WAIT = "WAIT"
    NEGOTIATE = "NEGOTIATE"
    UPSELL = "UPSELL"
    REJECT = "REJECT"
    BUILD_PORTFOLIO_FIRST = "BUILD_PORTFOLIO_FIRST"
    PARTNER = "PARTNER"
    OUTSOURCE = "OUTSOURCE"


class MarketIntelligenceReport(BaseModel):
    """Structured Market Intelligence Analytics."""
    id: str = Field(default_factory=lambda: f"mkt_{uuid.uuid4().hex[:12]}")
    category: str = Field(description="Target market/tech category (e.g., Python FastAPI, Next.js, AI Agents)")
    demand_score: float = Field(default=75.0, description="Demand score (0.0 to 100.0)")
    rate_benchmark_hourly: float = Field(default=85.0, description="Market average hourly rate USD")
    rate_benchmark_fixed: float = Field(default=4500.0, description="Market average fixed project rate USD")
    remote_hiring_trend: str = Field(default="HIGH_GROWTH", description="HIGH_GROWTH, STABLE, DECLINING")
    top_countries: List[str] = Field(default_factory=lambda: ["USA", "United Kingdom", "Germany", "Canada", "Australia"])
    seasonality_notes: str = Field(default="Strong Q3/Q4 demand for AI automation & RevOps integration.")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ClientPsychologyProfile(BaseModel):
    """Client Psychology Persona Profile."""
    id: str = Field(default_factory=lambda: f"psy_{uuid.uuid4().hex[:12]}")
    client_id: str
    persona_type: ClientArchetype = Field(default=ClientArchetype.STARTUP_FOUNDER)
    communication_style: str = Field(default="DIRECT_ROI", description="DIRECT_ROI, FORMAL_ENTERPRISE, CASUAL_TECH, CONSULTATIVE")
    trust_strategy: str = Field(default="Provide case study metrics, rapid prototype guarantee, and clear milestone breakdown.")
    pricing_sensitivity: str = Field(default="MODERATE", description="LOW, MODERATE, HIGH, PRICE_INSENSITIVE")
    decision_style: str = Field(default="FAST_DECISIVE", description="FAST_DECISIVE, COMMITTEE_CONSENSUS, ANALYTICAL, RISK_AVERSE")
    risk_tolerance: float = Field(default=0.6, description="Risk tolerance rating (0.0 to 1.0)")
    urgency_level: str = Field(default="HIGH", description="LOW, MEDIUM, HIGH, IMMEDIATE")
    recommendations: List[str] = Field(default_factory=list, description="Specific psychological positioning tips")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class OpportunityScoreV2(BaseModel):
    """Opportunity Intelligence 2.0 Evaluation (13 Score Dimensions)."""
    id: str = Field(default_factory=lambda: f"opp2_{uuid.uuid4().hex[:12]}")
    opportunity_id: str
    win_probability: float = Field(default=0.75, description="Predicted win probability (0.0 to 1.0)")
    profit_score: float = Field(default=85.0, description="Profit margin score (0-100)")
    risk_score: float = Field(default=0.15, description="Risk rating (0.0 to 1.0)")
    competition_score: float = Field(default=40.0, description="Competitor density rating (0-100)")
    urgency_score: float = Field(default=80.0, description="Client urgency rating (0-100)")
    relationship_value: float = Field(default=70.0, description="Existing relationship/trust score")
    portfolio_value: float = Field(default=85.0, description="Case study & branding value score")
    learning_value: float = Field(default=75.0, description="AI model capability expansion score")
    future_revenue: float = Field(default=15000.0, description="Estimated 12-month follow-on ARR USD")
    maintenance_potential: float = Field(default=80.0, description="AMC support contract conversion score")
    upsell_potential: float = Field(default=85.0, description="Account expansion score")
    referral_potential: float = Field(default=75.0, description="Network referral score")
    strategic_importance: float = Field(default=90.0, description="Core business strategic alignment score")
    final_priority_score: float = Field(default=84.5, description="Composite weighted priority score (0-100)")
    explanations: Dict[str, str] = Field(default_factory=dict, description="Detailed score rationale by dimension")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CompetitorPricingAnalysis(BaseModel):
    """Competitor Pricing Analysis."""
    id: str = Field(default_factory=lambda: f"prc_{uuid.uuid4().hex[:12]}")
    opportunity_id: str
    market_average_price_usd: float = Field(default=5000.0)
    competitor_min_price_usd: float = Field(default=2500.0)
    competitor_max_price_usd: float = Field(default=8500.0)
    recommended_bid_usd: float = Field(default=4800.0)
    min_profitable_bid_usd: float = Field(default=3200.0)
    max_acceptable_bid_usd: float = Field(default=6500.0)
    pricing_confidence: float = Field(default=0.88)
    rationale: str = Field(default="Positioned at sweet spot: 5% below market average with high-value SLA inclusion.")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class OutreachStrategyRecord(BaseModel):
    """Hyper-Personalized Multi-Channel Outreach Record."""
    id: str = Field(default_factory=lambda: f"out_{uuid.uuid4().hex[:12]}")
    client_id: Optional[str] = None
    opportunity_id: Optional[str] = None
    channel: OutreachChannel = Field(default=OutreachChannel.EMAIL)
    subject: str = Field(default="Custom AI Solution Architecture for Your SaaS Platform")
    message_body: str = Field(description="Personalized non-generic proposal text")
    rationale: str = Field(description="Why this channel & messaging was selected")
    status: str = Field(default="GENERATED", description="GENERATED, SENT, REPLIED, CONVERTED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ProposalPsychologyConfig(BaseModel):
    """Dynamic Proposal Psychological Alignment Config."""
    tone: str = Field(default="CONFIDENT_AUTHORITATIVE", description="CONFIDENT_AUTHORITATIVE, CONSULTATIVE, INNOVATIVE, CONSERVATIVE")
    structure: List[str] = Field(default_factory=lambda: ["Executive Summary", "Architectural Blueprint", "ROI & Margin Matrix", "Guarantees & Risk Mitigation", "Milestones & CTA"])
    social_proof_type: str = Field(default="ENTERPRISE_METRICS", description="ENTERPRISE_METRICS, CASE_STUDIES, CLIENT_TESTIMONIALS")
    guarantees: List[str] = Field(default_factory=lambda: ["100% On-Time Delivery Guarantee", "14-Day Post-Launch Support Included", "Zero Downtime Deployment"])
    call_to_action: str = Field(default="Book 15-Min Architecture Kickoff Call")


class WinPredictionRecord(BaseModel):
    """Win Probability AI Prediction & Improvement Record."""
    id: str = Field(default_factory=lambda: f"win_{uuid.uuid4().hex[:12]}")
    opportunity_id: str
    win_chance_percent: float = Field(default=78.5)
    negotiation_chance_percent: float = Field(default=35.0)
    rejection_chance_percent: float = Field(default=12.0)
    ghosting_chance_percent: float = Field(default=9.5)
    upsell_chance_percent: float = Field(default=65.0)
    maintenance_chance_percent: float = Field(default=80.0)
    rationale: str = Field(default="High win probability due to exact stack match and competitive price positioning.")
    improvement_suggestions: List[str] = Field(default_factory=lambda: ["Add 1-minute loom demo video link", "Offer 5% discount for 50% upfront deposit"])
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AcquisitionLearningLog(BaseModel):
    """Strategic Acquisition Learning Loop Event."""
    id: str = Field(default_factory=lambda: f"lrn_{uuid.uuid4().hex[:12]}")
    deal_id: str
    client_id: Optional[str] = None
    outcome: str = Field(description="WON, LOST, NEGOTIATED")
    original_pricing_usd: float
    actual_pricing_usd: float
    lessons_learned: List[str] = Field(default_factory=list)
    strategic_recommendations: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CEOAcquisitionDashboardData(BaseModel):
    """Unified CEO Client Acquisition Machine Dashboard Data."""
    todays_opportunities: List[Dict[str, Any]] = Field(default_factory=list)
    highest_profit_jobs: List[Dict[str, Any]] = Field(default_factory=list)
    highest_win_probability_jobs: List[Dict[str, Any]] = Field(default_factory=list)
    highest_strategic_value_jobs: List[Dict[str, Any]] = Field(default_factory=list)
    market_trends: List[Dict[str, Any]] = Field(default_factory=list)
    country_distribution: Dict[str, int] = Field(default_factory=dict)
    platform_distribution: Dict[str, int] = Field(default_factory=dict)
    top_industries: List[Dict[str, Any]] = Field(default_factory=list)
    risk_alerts: List[Dict[str, Any]] = Field(default_factory=list)
    recommended_ceo_actions: List[Dict[str, Any]] = Field(default_factory=list)
