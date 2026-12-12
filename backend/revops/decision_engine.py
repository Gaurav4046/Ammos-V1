"""
AI Money Machine OS (AMMOS) v2 - Business Decision Engine
Multi-criteria evaluation engine that weighs Profit, Risk, Execution Capacity,
Client Score, and History to issue autonomous strategic business recommendations.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.revops.models import BusinessDecisionRecord, DecisionOutcome

logger = structlog.get_logger("ammos.revops.decision_engine")


class BusinessDecisionEngine:
    """Enterprise Business Decision Matrix Engine."""

    def __init__(self):
        self._decisions: Dict[str, BusinessDecisionRecord] = {}
        self._lock = threading.RLock()
        self._seed_default_decisions()

    def _seed_default_decisions(self):
        """Initial production seed (starts empty for clean business operations)."""
        pass

    def evaluate_opportunity(
        self,
        opportunity_id: str,
        deal_amount_usd: float,
        estimated_cost_usd: float,
        risk_score: float,
        current_capacity_percent: float,
        client_score: float = 50.0,
        client_id: Optional[str] = None,
        deal_id: Optional[str] = None
    ) -> BusinessDecisionRecord:
        """Evaluate project proposal against financial, risk, and capacity matrix."""
        with self._lock:
            profit = max(0.0, deal_amount_usd - estimated_cost_usd)
            profit_margin_pct = (profit / deal_amount_usd * 100.0) if deal_amount_usd > 0 else 0.0
            
            # Decision Tree Heuristic
            outcome = DecisionOutcome.ACCEPT
            rationale = []
            
            # 1. High Risk Check
            if risk_score >= 0.70:
                if profit_margin_pct < 40.0:
                    outcome = DecisionOutcome.REJECT
                    rationale.append("High technical risk (>0.70) with inadequate profit margin (<40%).")
                else:
                    outcome = DecisionOutcome.OUTSOURCE
                    rationale.append("High technical risk with strong margin. Recommend outsourcing specialized sub-components.")
            
            # 2. Capacity Constraint Check
            elif current_capacity_percent >= 90.0:
                if client_score >= 80.0:
                    outcome = DecisionOutcome.DELAY
                    rationale.append("Agency capacity at peak (>90%). Recommend delaying start date by 2 weeks for premium client.")
                else:
                    outcome = DecisionOutcome.OUTSOURCE
                    rationale.append("Agency capacity constrained (>90%). Recommend contracting external execution team.")

            # 3. Margin & Pricing Check
            elif profit_margin_pct < 20.0:
                if client_score >= 85.0:
                    outcome = DecisionOutcome.DISCOUNT
                    rationale.append("Low margin but strategic enterprise client. Approved discount to retain relationship.")
                else:
                    outcome = DecisionOutcome.NEGOTIATE
                    rationale.append("Profit margin below 20% threshold. Recommend negotiating price increase or scope reduction.")

            # 4. Standard Green-Light Check
            else:
                outcome = DecisionOutcome.ACCEPT
                rationale.append(f"Strong strategic fit. Expected net profit ${profit:,.2f} ({profit_margin_pct:.1f}% margin), manageable risk ({risk_score:.2f}).")

            decision_record = BusinessDecisionRecord(
                opportunity_id=opportunity_id,
                deal_id=deal_id,
                client_id=client_id,
                decision=outcome,
                profit_impact_usd=round(profit, 2),
                risk_score=round(risk_score, 2),
                capacity_usage_percent=round(current_capacity_percent, 2),
                client_score=round(client_score, 2),
                rationale=" ".join(rationale)
            )
            self._decisions[decision_record.id] = decision_record
            logger.info("Executed Business Decision Evaluation", decision_id=decision_record.id, outcome=outcome.value, profit=profit)
            return decision_record

    def list_decisions(self) -> List[BusinessDecisionRecord]:
        """Return history of business decisions."""
        with self._lock:
            return list(self._decisions.values())

    def clear(self):
        """Reset decision store."""
        with self._lock:
            self._decisions.clear()
            self._seed_default_decisions()


# Singleton Instance
decision_engine = BusinessDecisionEngine()
