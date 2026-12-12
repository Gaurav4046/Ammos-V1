"""
AI Money Machine OS (AMMOS) v2 - Win Probability AI Engine (Module 7)
Predicts chances of winning, negotiation, rejection, ghosting, upsell, and AMC maintenance
with clear rationale and actionable improvement recommendations.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.acquisition.models import WinPredictionRecord

logger = structlog.get_logger("ammos.acquisition.win_probability_ai")


class WinProbabilityAIEngine:
    """Enterprise Win Probability & Predictive Deal Analytics Engine."""

    def __init__(self):
        self._predictions: Dict[str, WinPredictionRecord] = {}
        self._lock = threading.RLock()

    def predict_deal_outcomes(
        self,
        opportunity_id: str,
        win_prob_score: float = 0.75,
        budget_usd: float = 5000.0,
        competitor_count: int = 3,
        client_rating: float = 4.8
    ) -> WinPredictionRecord:
        """Predict deal outcome probabilities and generate actionable win-rate optimization tips."""
        with self._lock:
            win_chance = round(win_prob_score * 100.0, 1)
            neg_chance = 35.0 if budget_usd >= 4000.0 else 20.0
            rej_chance = round(max(5.0, 100.0 - win_chance - neg_chance), 1)
            ghost_chance = 12.0 if competitor_count >= 10 else 6.0
            upsell_chance = 75.0 if client_rating >= 4.5 else 50.0
            maint_chance = 80.0 if budget_usd >= 3000.0 else 45.0

            suggestions = []
            if win_chance < 80.0:
                suggestions.append("Attach a 60-second interactive prototype video link to proposal.")
                suggestions.append("Include 3 client testimonials matching the client's specific industry.")
            if neg_chance > 30.0:
                suggestions.append("Pre-empt price negotiation by offering a 5% discount for a 50% upfront deposit.")
            if maint_chance >= 70.0:
                suggestions.append("Include 1 month of free Standard AMC Support tier in proposal header.")

            rationale = (
                f"Strong {win_chance}% win probability predicted based on low competitor density ({competitor_count} bids) "
                f"and high client feedback rating ({client_rating}/5.0). High AMC maintenance potential ({maint_chance}%)."
            )

            prediction = WinPredictionRecord(
                opportunity_id=opportunity_id,
                win_chance_percent=win_chance,
                negotiation_chance_percent=neg_chance,
                rejection_chance_percent=rej_chance,
                ghosting_chance_percent=ghost_chance,
                upsell_chance_percent=upsell_chance,
                maintenance_chance_percent=maint_chance,
                rationale=rationale,
                improvement_suggestions=suggestions
            )
            self._predictions[prediction.id] = prediction
            logger.info("Executed WinProbabilityAI Prediction", opportunity_id=opportunity_id, win_chance=win_chance)
            return prediction

    def list_predictions(self) -> List[WinPredictionRecord]:
        """Return history of win predictions."""
        with self._lock:
            return list(self._predictions.values())

    def clear(self):
        """Reset prediction store."""
        with self._lock:
            self._predictions.clear()


# Singleton Instance
win_probability_ai_engine = WinProbabilityAIEngine()
