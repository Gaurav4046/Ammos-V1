"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Opportunity Intelligence Engines
Implements Opportunity Scoring, Risk Analysis, Profit Estimation, and Priority Calculation.
Integrated with Universal Project Decision Engine V2.
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.opportunity.universal_decision_engine import universal_decision_engine

logger = structlog.get_logger("ammos.opportunity.engines")


class OpportunityScoringEngine:
    """Calculates confidence score (0.0 - 1.0) evaluating market demand, description clarity, and skill match."""

    def calculate_confidence_score(
        self,
        budget: float,
        title: str,
        description: str,
        required_skills: List[str],
        category: str
    ) -> float:
        """Compute normalized confidence score from 0.0 to 1.0."""
        # 1. Budget Score Weight (0.35)
        budget_norm = min(1.0, max(0.1, budget / 5000.0))

        # 2. Clarity & Description Length Weight (0.25)
        desc_length = len(description.strip())
        clarity_norm = min(1.0, max(0.2, desc_length / 300.0))

        # 3. Required Skills Specificity Weight (0.20)
        skills_count = len(required_skills)
        skill_norm = min(1.0, max(0.3, skills_count / 5.0))

        # 4. Category Demand Weight (0.20)
        category_weights = {
            "WEB_DEVELOPMENT": 0.95,
            "PYTHON_AUTOMATION": 0.90,
            "DIGITAL_PRODUCTS": 0.85,
            "AI_CONTENT": 0.80,
            "GENERAL": 0.60
        }
        cat_norm = category_weights.get(category.upper(), 0.65)

        score = (0.35 * budget_norm) + (0.25 * clarity_norm) + (0.20 * skill_norm) + (0.20 * cat_norm)
        final_score = round(min(1.0, max(0.0, score)), 4)
        logger.debug("Calculated confidence score", score=final_score, title=title)
        return final_score


class OpportunityRiskAnalyzer:
    """Evaluates financial uncertainty, scope ambiguity, and skill complexity into a risk score (0.0 - 1.0)."""

    def analyze_risk(
        self,
        budget: float,
        description: str,
        required_skills: List[str],
        category: str
    ) -> float:
        """Compute normalized risk score from 0.0 to 1.0 (higher = riskier)."""
        # Scope Ambiguity Risk (Vague/short descriptions increase risk)
        desc_len = len(description.strip())
        ambiguity_risk = 0.6 if desc_len < 50 else (0.4 if desc_len < 150 else 0.15)

        # Financial Complexity Risk
        budget_risk = 0.40 if budget < 100.0 else (0.20 if budget < 1000.0 else 0.10)

        # Technical Complexity Risk
        skill_risk = min(0.40, len(required_skills) * 0.06)

        risk = (0.45 * ambiguity_risk) + (0.35 * budget_risk) + (0.20 * skill_risk)
        final_risk = round(min(1.0, max(0.0, risk)), 4)
        logger.debug("Analyzed opportunity risk", risk_score=final_risk)
        return final_risk


class OpportunityProfitEstimator:
    """Calculates estimated cost, hours, and net profit margin for an opportunity using Universal Capability Decomposition."""

    def estimate_profitability(
        self,
        budget: float,
        category: str,
        risk_score: float,
        base_hourly_rate: float = 35.0,
        title: str = "",
        description: str = "",
        required_skills: Optional[List[str]] = None
    ) -> Dict[str, float]:
        """Return dict with estimated_cost, estimated_profit, and estimated_hours."""
        # Run Universal Decision Engine decomposition for realistic AI-automated cost
        decision_res = universal_decision_engine.evaluate_project(
            title=title or f"{category} Project",
            stated_budget=budget,
            description=description,
            required_skills=required_skills or [],
            category=category,
            human_hourly_rate=base_hourly_rate
        )

        estimated_hours = decision_res.estimated_human_hours + decision_res.estimated_ai_hours
        estimated_cost = decision_res.commercials.internal_cost_usd
        estimated_profit = decision_res.commercials.net_profit_usd

        return {
            "estimated_hours": round(estimated_hours, 2),
            "estimated_cost": round(estimated_cost, 2),
            "estimated_profit": round(estimated_profit, 2)
        }


class OpportunityPriorityCalculator:
    """Calculates composite priority score (0.0 - 100.0) combining confidence, profit ratio, and risk."""

    def calculate_priority(
        self,
        confidence_score: float,
        risk_score: float,
        estimated_budget: float,
        estimated_profit: float
    ) -> float:
        """Compute priority score 0.0 - 100.0."""
        profit_ratio = max(0.0, min(1.0, estimated_profit / estimated_budget if estimated_budget > 0 else 0.0))

        score = (confidence_score * 40.0) + (profit_ratio * 40.0) + ((1.0 - risk_score) * 20.0)
        final_priority = round(min(100.0, max(0.0, score)), 2)
        logger.debug("Calculated priority score", priority_score=final_priority)
        return final_priority
