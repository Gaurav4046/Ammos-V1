"""
AI Money Machine OS (AMMOS) v2 - Opportunity Intelligence 2.0 Engine (Module 3)
Calculates 13 multi-dimensional opportunity scores with detailed rationale
to maximize Profit, Win Rate, Client Quality, and Long-Term Lifetime Value.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.acquisition.models import OpportunityScoreV2

logger = structlog.get_logger("ammos.acquisition.opportunity_intelligence")


class OpportunityIntelligence2Engine:
    """Enterprise Opportunity Intelligence 2.0 Scoring Engine."""

    def __init__(self):
        self._scores: Dict[str, OpportunityScoreV2] = {}
        self._lock = threading.RLock()

    def evaluate_opportunity_v2(
        self,
        opportunity_id: str,
        budget_usd: float,
        estimated_cost_usd: float,
        tech_match_percent: float = 90.0,
        competitor_count: int = 3,
        client_rating: float = 4.8,
        urgency_level: str = "HIGH",
        client_history_spend: float = 0.0
    ) -> OpportunityScoreV2:
        """Compute 13 multi-dimensional opportunity scores with comprehensive explanations."""
        with self._lock:
            # 1. Profit Score
            profit = max(0.0, budget_usd - estimated_cost_usd)
            margin_pct = (profit / budget_usd * 100.0) if budget_usd > 0 else 0.0
            profit_score = min(100.0, margin_pct * 2.0)
            
            # 2. Win Probability Heuristic
            win_prob = 0.50
            if tech_match_percent >= 85.0:
                win_prob += 0.20
            if competitor_count <= 5:
                win_prob += 0.15
            if budget_usd >= estimated_cost_usd:
                win_prob += 0.10
            win_prob = min(0.95, max(0.15, win_prob))

            # 3. Risk Score
            risk_score = 0.15 if tech_match_percent >= 80.0 else 0.45
            
            # 4. Competition Score
            comp_score = max(10.0, 100.0 - (competitor_count * 12.0))
            
            # 5. Urgency Score
            urgency_score = 90.0 if urgency_level == "HIGH" else (70.0 if urgency_level == "MEDIUM" else 40.0)

            # 6. Relationship Value
            rel_value = min(100.0, 50.0 + (client_history_spend / 500.0))

            # 7. Portfolio Value & Case Study Branding
            port_value = 85.0 if budget_usd >= 5000.0 else 60.0

            # 8. Learning Value (AI expansion)
            learn_value = 80.0

            # 9. Future Revenue (Est. ARR impact)
            future_rev = budget_usd * 2.5 if client_rating >= 4.5 else budget_usd * 1.2

            # 10. Maintenance Potential (AMC SLA)
            maint_potential = 85.0 if budget_usd >= 3000.0 else 50.0

            # 11. Upsell Potential
            upsell_potential = 80.0 if client_history_spend > 0 else 60.0

            # 12. Referral Potential
            ref_potential = 85.0 if client_rating >= 4.5 else 50.0

            # 13. Strategic Importance
            strat_importance = 90.0 if (profit_score >= 70.0 and win_prob >= 0.70) else 65.0

            # Unified Composite Priority Score Formulation
            composite_score = (
                (win_prob * 30.0) +
                (profit_score * 0.25) +
                (comp_score * 0.15) +
                (maint_potential * 0.15) +
                (strat_importance * 0.15)
            )
            composite_score = round(min(100.0, composite_score), 1)

            explanations = {
                "win_probability": f"{win_prob*100:.0f}% win chance due to {tech_match_percent:.0f}% tech stack alignment and low competitor density.",
                "profit_score": f"${profit:,.2f} estimated net profit ({margin_pct:.1f}% net profit margin).",
                "risk_score": f"{risk_score:.2f} risk assessment rating.",
                "strategic_importance": f"{strat_importance:.0f}/100 high strategic fit for agency growth and revenue scaling."
            }

            score_record = OpportunityScoreV2(
                opportunity_id=opportunity_id,
                win_probability=round(win_prob, 2),
                profit_score=round(profit_score, 1),
                risk_score=round(risk_score, 2),
                competition_score=round(comp_score, 1),
                urgency_score=round(urgency_score, 1),
                relationship_value=round(rel_value, 1),
                portfolio_value=round(port_value, 1),
                learning_value=round(learn_value, 1),
                future_revenue=round(future_rev, 2),
                maintenance_potential=round(maint_potential, 1),
                upsell_potential=round(upsell_potential, 1),
                referral_potential=round(ref_potential, 1),
                strategic_importance=round(strat_importance, 1),
                final_priority_score=composite_score,
                explanations=explanations
            )
            self._scores[score_record.id] = score_record
            logger.info("Calculated OpportunityScoreV2", opportunity_id=opportunity_id, final_priority=composite_score, win_prob=win_prob)
            return score_record

    def get_score(self, score_id: str) -> Optional[OpportunityScoreV2]:
        """Get score record by ID."""
        with self._lock:
            return self._scores.get(score_id)

    def list_scores(self) -> List[OpportunityScoreV2]:
        """Return history of evaluated opportunity 2.0 scores."""
        with self._lock:
            return list(self._scores.values())

    def clear(self):
        """Reset score store."""
        with self._lock:
            self._scores.clear()


# Singleton Instance
opportunity_intelligence_v2_engine = OpportunityIntelligence2Engine()
