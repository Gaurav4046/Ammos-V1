"""
AI Money Machine OS (AMMOS) v2 - Client Acquisition Intelligence Service
High-level application service orchestrating client acquisition workflows and Master Brain strategic recommendations.
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.acquisition.models import (
    MarketIntelligenceReport, ClientPsychologyProfile, OpportunityScoreV2,
    CompetitorPricingAnalysis, OutreachStrategyRecord, CEOAcquisitionDecision,
    ClientArchetype
)
from backend.acquisition.market_intelligence import market_intelligence_engine
from backend.acquisition.client_psychology import client_psychology_engine
from backend.acquisition.opportunity_intelligence import opportunity_intelligence_v2_engine
from backend.acquisition.competitor_intelligence import competitor_intelligence_engine
from backend.acquisition.outreach_intelligence import outreach_intelligence_engine
from backend.acquisition.win_probability_ai import win_probability_ai_engine

logger = structlog.get_logger("ammos.services.acquisition_service")


class AcquisitionService:
    """Enterprise Client Acquisition Machine Service."""

    def evaluate_and_plan_acquisition(
        self,
        opportunity_id: str,
        client_name: str,
        company_name: str,
        project_topic: str,
        budget_usd: float,
        estimated_cost_usd: float,
        job_description: str = ""
    ) -> Dict[str, Any]:
        """Perform end-to-end client acquisition intelligence evaluation."""

        # 1. Market Intelligence
        market = market_intelligence_engine.analyze_category(project_topic)

        # 2. Client Psychology Analysis
        psychology = client_psychology_engine.analyze_client_psychology(
            client_id=f"cli_{opportunity_id}",
            company_name=company_name,
            job_title=client_name,
            description_text=job_description
        )

        # 3. Opportunity Scoring 2.0 (13 Dimensions)
        scores = opportunity_intelligence_v2_engine.evaluate_opportunity_v2(
            opportunity_id=opportunity_id,
            budget_usd=budget_usd,
            estimated_cost_usd=estimated_cost_usd,
            tech_match_percent=92.0,
            competitor_count=3,
            client_rating=4.9
        )

        # 4. Competitor Pricing Analysis
        pricing = competitor_intelligence_engine.analyze_competitor_pricing(
            opportunity_id=opportunity_id,
            client_budget_usd=budget_usd,
            estimated_cost_usd=estimated_cost_usd,
            category=project_topic
        )

        # 5. Personalized Outreach Strategy
        outreach = outreach_intelligence_engine.generate_outreach_strategy(
            client_name=client_name,
            company_name=company_name,
            project_topic=project_topic,
            persona=psychology.persona_type,
            opportunity_id=opportunity_id
        )

        # 6. Win Probability AI Prediction
        prediction = win_probability_ai_engine.predict_deal_outcomes(
            opportunity_id=opportunity_id,
            win_prob_score=scores.win_probability,
            budget_usd=budget_usd
        )

        # 7. CEO Strategic Decision Recommendation
        ceo_decision = CEOAcquisitionDecision.BID
        if scores.final_priority_score < 40.0:
            ceo_decision = CEOAcquisitionDecision.REJECT
        elif scores.profit_score < 25.0:
            ceo_decision = CEOAcquisitionDecision.NEGOTIATE
        elif scores.portfolio_value >= 85.0 and scores.profit_score < 40.0:
            ceo_decision = CEOAcquisitionDecision.BUILD_PORTFOLIO_FIRST

        logger.info(
            "Executed full acquisition plan",
            opportunity_id=opportunity_id,
            ceo_decision=ceo_decision.value,
            priority_score=scores.final_priority_score
        )

        return {
            "opportunity_id": opportunity_id,
            "ceo_decision": ceo_decision.value,
            "scores_v2": scores.model_dump(),
            "client_psychology": psychology.model_dump(),
            "competitor_pricing": pricing.model_dump(),
            "outreach": outreach.model_dump(),
            "win_prediction": prediction.model_dump(),
            "market_intelligence": market.model_dump()
        }


# Singleton Service Instance
acquisition_service = AcquisitionService()
