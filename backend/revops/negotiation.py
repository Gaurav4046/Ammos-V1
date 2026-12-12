"""
AI Money Machine OS (AMMOS) v2 - Negotiation Intelligence Engine
Tracks negotiation history, counter-offers, acceptance probability, and strategy advice.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.revops.models import NegotiationRecord

logger = structlog.get_logger("ammos.revops.negotiation")


class NegotiationEngine:
    """Enterprise Deal Negotiation & Pricing Strategy Engine."""

    def __init__(self):
        self._history: Dict[str, NegotiationRecord] = {}
        self._lock = threading.RLock()
        self._seed_default_negotiations()

    def _seed_default_negotiations(self):
        """Initial production seed (starts empty for clean business operations)."""
        pass

    def record_offer(
        self,
        deal_id: str,
        client_id: str,
        offer_type: str,
        amount_usd: float,
        terms: str = "",
        counter_offer_amount_usd: Optional[float] = None
    ) -> NegotiationRecord:
        """Record an offer or counter-offer in negotiation history."""
        with self._lock:
            # Calculate win probability heuristic
            prob = 0.50
            if counter_offer_amount_usd and amount_usd > 0:
                ratio = counter_offer_amount_usd / amount_usd
                if ratio >= 0.90:
                    prob = 0.90
                elif ratio >= 0.80:
                    prob = 0.75
                elif ratio >= 0.70:
                    prob = 0.50
                else:
                    prob = 0.25
            else:
                prob = 0.80

            strategy = f"Offer ratio is {prob*100:.0f}% favorable. "
            if prob >= 0.75:
                strategy += "Strong alignment. Recommend closing deal with minor scope adjustment."
            else:
                strategy += "Significant margin gap. Recommend offering milestone-based scope reduction instead of direct price discount."

            record = NegotiationRecord(
                deal_id=deal_id,
                client_id=client_id,
                offer_type=offer_type,
                amount_usd=amount_usd,
                terms=terms,
                counter_offer_amount_usd=counter_offer_amount_usd,
                acceptance_probability=prob,
                strategy_notes=strategy
            )
            self._history[record.id] = record
            logger.info("Recorded negotiation entry", record_id=record.id, deal_id=deal_id, prob=prob)
            return record

    def get_negotiation_history(self, deal_id: str) -> List[NegotiationRecord]:
        """Fetch chronological negotiation history for a deal."""
        with self._lock:
            return [n for n in self._history.values() if n.deal_id == deal_id]

    def clear(self):
        """Reset negotiation store."""
        with self._lock:
            self._history.clear()
            self._seed_default_contracts = self._seed_default_negotiations()


# Singleton Instance
negotiation_engine = NegotiationEngine()
