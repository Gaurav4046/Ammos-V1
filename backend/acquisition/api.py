"""
AI Money Machine OS (AMMOS) v2 - Client Acquisition Intelligence REST API Router
Exposes endpoints for Market Intelligence, Client Psychology, Opportunity Intelligence 2.0,
Competitor Pricing, Outreach Intelligence, Proposal Psychology, Win Probability AI, Learning Loop, and CEO Dashboard.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.acquisition.models import (
    MarketIntelligenceReport, ClientPsychologyProfile, OpportunityScoreV2,
    CompetitorPricingAnalysis, OutreachStrategyRecord, ProposalPsychologyConfig,
    WinPredictionRecord, AcquisitionLearningLog, CEOAcquisitionDashboardData,
    ClientArchetype, OutreachChannel
)
from backend.acquisition.market_intelligence import market_intelligence_engine
from backend.acquisition.client_psychology import client_psychology_engine
from backend.acquisition.opportunity_intelligence import opportunity_intelligence_v2_engine
from backend.acquisition.competitor_intelligence import competitor_intelligence_engine
from backend.acquisition.outreach_intelligence import outreach_intelligence_engine
from backend.acquisition.proposal_psychology import proposal_psychology_engine
from backend.acquisition.win_probability_ai import win_probability_ai_engine
from backend.acquisition.learning_loop import acquisition_learning_loop_engine

router = APIRouter(prefix="/api/v1/acquisition", tags=["Client Acquisition Intelligence"])


# Request Schemas
class AnalyzePsychologyRequest(BaseModel):
    client_id: str
    company_name: str = Field(default="")
    job_title: str = Field(default="")
    description_text: str = Field(default="")


class EvaluateOpportunityV2Request(BaseModel):
    opportunity_id: str
    budget_usd: float
    estimated_cost_usd: float
    tech_match_percent: float = Field(default=90.0)
    competitor_count: int = Field(default=3)
    client_rating: float = Field(default=4.8)
    urgency_level: str = Field(default="HIGH")
    client_history_spend: float = Field(default=0.0)


class CompetitorPricingRequest(BaseModel):
    opportunity_id: str
    client_budget_usd: float
    estimated_cost_usd: float
    category: str = Field(default="Software Engineering")


class GenerateOutreachRequest(BaseModel):
    client_name: str
    company_name: str = Field(default="")
    project_topic: str
    persona: ClientArchetype = Field(default=ClientArchetype.STARTUP_FOUNDER)
    client_id: Optional[str] = None
    opportunity_id: Optional[str] = None


class RecordOutcomeRequest(BaseModel):
    deal_id: str
    outcome: str = Field(description="WON, LOST, NEGOTIATED")
    original_pricing_usd: float
    actual_pricing_usd: float
    client_id: Optional[str] = None
    notes: str = Field(default="")


# Endpoints

@router.get("/dashboard", response_model=CEOAcquisitionDashboardData)
def get_ceo_acquisition_dashboard():
    """Fetch unified CEO Client Acquisition Machine Dashboard data."""
    scores = opportunity_intelligence_v2_engine.list_scores()
    high_profit = sorted(scores, key=lambda s: s.profit_score, reverse=True)[:5]
    high_win = sorted(scores, key=lambda s: s.win_probability, reverse=True)[:5]
    high_strat = sorted(scores, key=lambda s: s.strategic_importance, reverse=True)[:5]
    
    market_summary = market_intelligence_engine.get_market_trends_summary()

    return CEOAcquisitionDashboardData(
        todays_opportunities=[s.model_dump() for s in scores[:5]],
        highest_profit_jobs=[s.model_dump() for s in high_profit],
        highest_win_probability_jobs=[s.model_dump() for s in high_win],
        highest_strategic_value_jobs=[s.model_dump() for s in high_strat],
        market_trends=market_summary["top_categories"],
        country_distribution={"USA": 65, "United Kingdom": 15, "Germany": 10, "Canada": 5, "Australia": 5},
        platform_distribution={"Upwork": 45, "Fiverr": 25, "Freelancer": 15, "Direct/LinkedIn": 15},
        top_industries=[
            {"industry": "AI & LLM Systems", "demand": "EXPONENTIAL"},
            {"industry": "Python FastAPI Microservices", "demand": "HIGH"},
            {"industry": "SaaS Full-Stack Dashboards", "demand": "HIGH"}
        ],
        risk_alerts=[
            {"alert_id": "alt_01", "type": "COMPETITOR_PRICE_PRESSURE", "severity": "MEDIUM", "message": "Increased bid competition on generic React frontends. Recommend pivoting to AI-driven Next.js portals."}
        ],
        recommended_ceo_actions=[
            {"action_id": "act_01", "recommendation": "BID", "target": "opp_saas_01", "rationale": "High win probability (88%) and strong profit margin ($5,075 net profit)."},
            {"action_id": "act_02", "recommendation": "UPSELL", "target": "cli_acceptance_corp", "rationale": "Client reached $14.5k spend milestone. Issue 24/7 SLA Priority Support proposal."}
        ]
    )


@router.get("/market-intelligence", response_model=List[MarketIntelligenceReport])
def list_market_intelligence():
    """List market demand & rate benchmark reports."""
    return market_intelligence_engine.list_reports()


@router.get("/market-intelligence/analyze", response_model=MarketIntelligenceReport)
def analyze_market_category(category: str = Query(..., min_length=1)):
    """Analyze market intelligence for a specific tech category."""
    return market_intelligence_engine.analyze_category(category)


@router.post("/psychology/analyze", response_model=ClientPsychologyProfile)
def analyze_client_psychology(req: AnalyzePsychologyRequest):
    """Classify client profile into 15 archetypes and output tailored psychology strategy."""
    return client_psychology_engine.analyze_client_psychology(
        client_id=req.client_id,
        company_name=req.company_name,
        job_title=req.job_title,
        description_text=req.description_text
    )


@router.post("/evaluate-v2", response_model=OpportunityScoreV2)
def evaluate_opportunity_v2(req: EvaluateOpportunityV2Request):
    """Compute 13 multi-dimensional opportunity scores with rationale."""
    return opportunity_intelligence_v2_engine.evaluate_opportunity_v2(
        opportunity_id=req.opportunity_id,
        budget_usd=req.budget_usd,
        estimated_cost_usd=req.estimated_cost_usd,
        tech_match_percent=req.tech_match_percent,
        competitor_count=req.competitor_count,
        client_rating=req.client_rating,
        urgency_level=req.urgency_level,
        client_history_spend=req.client_history_spend
    )


@router.post("/competitor-pricing", response_model=CompetitorPricingAnalysis)
def analyze_competitor_pricing(req: CompetitorPricingRequest):
    """Estimate competitor bid ranges and output recommended optimal pricing."""
    return competitor_intelligence_engine.analyze_competitor_pricing(
        opportunity_id=req.opportunity_id,
        client_budget_usd=req.client_budget_usd,
        estimated_cost_usd=req.estimated_cost_usd,
        category=req.category
    )


@router.post("/outreach/generate", response_model=OutreachStrategyRecord)
def generate_outreach_strategy(req: GenerateOutreachRequest):
    """Automatically select channel and generate personalized outreach."""
    return outreach_intelligence_engine.generate_outreach_strategy(
        client_name=req.client_name,
        company_name=req.company_name,
        project_topic=req.project_topic,
        persona=req.persona,
        client_id=req.client_id,
        opportunity_id=req.opportunity_id
    )


@router.get("/proposal-psychology", response_model=ProposalPsychologyConfig)
def get_proposal_psychology_config(persona: ClientArchetype = ClientArchetype.STARTUP_FOUNDER, budget_usd: float = 5000.0):
    """Get dynamic psychological proposal positioning config."""
    return proposal_psychology_engine.build_proposal_config(persona=persona, budget_usd=budget_usd)


@router.get("/win-probability", response_model=WinPredictionRecord)
def predict_win_probability(opportunity_id: str, win_prob_score: float = 0.75, budget_usd: float = 5000.0):
    """Predict deal win/negotiation/ghosting chances with improvement suggestions."""
    return win_probability_ai_engine.predict_deal_outcomes(
        opportunity_id=opportunity_id,
        win_prob_score=win_prob_score,
        budget_usd=budget_usd
    )


@router.post("/learning-loop/outcome", response_model=AcquisitionLearningLog)
def record_learning_outcome(req: RecordOutcomeRequest):
    """Record commercial deal outcome and store strategic learning recommendations."""
    return acquisition_learning_loop_engine.record_outcome(
        deal_id=req.deal_id,
        outcome=req.outcome,
        original_pricing_usd=req.original_pricing_usd,
        actual_pricing_usd=req.actual_pricing_usd,
        client_id=req.client_id,
        notes=req.notes
    )


@router.get("/learning-loop/logs", response_model=List[AcquisitionLearningLog])
def list_learning_logs():
    """List historical acquisition learning logs."""
    return acquisition_learning_loop_engine.list_learning_logs()
