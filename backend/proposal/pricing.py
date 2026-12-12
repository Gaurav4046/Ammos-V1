"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Pricing & Negotiation Engines
Implements Dynamic Pricing Engine, Profit Margin Calculator, and Negotiation Strategy Engine.
"""

from typing import Dict, Any, List, Optional
import structlog

logger = structlog.get_logger("ammos.proposal.pricing")


class ProfitMarginCalculator:
    """Calculates cost, profit, and enforces minimum net margin floor (50%)."""

    MIN_MARGIN_FLOOR: float = 0.50  # 50% profit margin floor requirement

    def calculate_margin(self, total_cost: float, target_price: Optional[float] = None) -> Dict[str, Any]:
        """Compute estimated cost, net profit, and margin percentage."""
        min_acceptable_price = round(total_cost / (1.0 - self.MIN_MARGIN_FLOOR), 2)
        final_price = max(target_price or min_acceptable_price, min_acceptable_price)
        net_profit = round(final_price - total_cost, 2)
        margin_percent = round((net_profit / final_price) * 100.0 if final_price > 0 else 0.0, 2)

        return {
            "estimated_cost": round(total_cost, 2),
            "estimated_profit": net_profit,
            "margin_percent": margin_percent,
            "min_acceptable_price": min_acceptable_price,
            "final_price": round(final_price, 2)
        }


class DynamicPricingEngine:
    """Computes dynamic value-based and cost-plus pricing strategies."""

    def __init__(self):
        self.margin_calculator = ProfitMarginCalculator()

    def calculate_pricing(
        self,
        estimated_hours: float,
        risk_score: float,
        category: str,
        target_budget: Optional[float] = None,
        base_hourly_rate: float = 50.0
    ) -> Dict[str, Any]:
        """Calculate dynamic pricing breakdown."""
        # 1. Base Cost
        base_cost = estimated_hours * base_hourly_rate
        # Buffer cost by risk score
        risk_buffered_cost = base_cost * (1.0 + risk_score)

        # 2. Category Uplift Factor
        category_multipliers = {
            "WEB_DEVELOPMENT": 1.20,
            "PYTHON_AUTOMATION": 1.15,
            "DIGITAL_PRODUCTS": 1.10,
            "AI_CONTENT": 1.05,
            "GENERAL": 1.00
        }
        multiplier = category_multipliers.get(category.upper(), 1.00)

        # 3. Derive Target Price
        margin_result = self.margin_calculator.calculate_margin(risk_buffered_cost, target_budget)
        raw_price = max(margin_result["min_acceptable_price"], (target_budget or margin_result["min_acceptable_price"])) * multiplier
        final_price = round(raw_price, 2)

        profit_info = self.margin_calculator.calculate_margin(risk_buffered_cost, final_price)

        return {
            "base_cost": round(base_cost, 2),
            "risk_buffered_cost": round(risk_buffered_cost, 2),
            "hourly_rate_used": base_hourly_rate,
            "estimated_hours": estimated_hours,
            "category_multiplier": multiplier,
            "final_price": profit_info["final_price"],
            "profit_metrics": profit_info
        }


class NegotiationStrategyEngine:
    """Generates multi-tier pricing options (Express, Standard, Economy) and counter-offer rules."""

    def generate_negotiation_tiers(self, standard_price: float, estimated_hours: float) -> Dict[str, Any]:
        """Generate 3-tier fallback negotiation options."""
        express_price = round(standard_price * 1.25, 2)
        economy_price = round(standard_price * 0.85, 2)
        floor_limit = round(standard_price * 0.70, 2)

        return {
            "tiers": {
                "EXPRESS": {
                    "price": express_price,
                    "timeline": "Fast-track 50% faster delivery",
                    "includes": "Priority worker assignment & 24/7 support"
                },
                "STANDARD": {
                    "price": standard_price,
                    "timeline": "Standard schedule",
                    "includes": "Complete WBS scope & 30-day warranty"
                },
                "ECONOMY": {
                    "price": economy_price,
                    "timeline": "Extended delivery (+40% time)",
                    "includes": "Core deliverables only, email support"
                }
            },
            "floor_limit_price": floor_limit,
            "counter_offer_rule": "Accept counters down to floor limit; if below floor limit, reduce scope or reject."
        }
