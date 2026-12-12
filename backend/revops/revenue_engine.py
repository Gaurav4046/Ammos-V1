"""
AI Money Machine OS (AMMOS) v2 - Revenue Analytics Engine
Computes MRR, ARR, LTV, Net Profit Margins, Weighted Pipeline Values, and Revenue Forecasts.
"""

from typing import Dict, Any, List
import threading
import structlog

from backend.revops.models import RevenueDashboardMetrics

logger = structlog.get_logger("ammos.revops.revenue_engine")


class RevenueEngine:
    """Enterprise Financial Analytics & Predictive Revenue Engine."""

    def __init__(self):
        self._lock = threading.RLock()

    def calculate_metrics(
        self,
        opportunities: List[Dict[str, Any]],
        proposals: List[Dict[str, Any]],
        clients: List[Dict[str, Any]],
        contracts: List[Dict[str, Any]]
    ) -> RevenueDashboardMetrics:
        """Compute live enterprise revenue, pipeline, MRR/ARR, and profit margin analytics."""
        with self._lock:
            total_ops = len(opportunities)
            qualified_ops = sum(1 for o in opportunities if o.get("score", 0.0) >= 70.0)
            
            waiting_proposals = sum(1 for p in proposals if p.get("status") in ["DRAFT", "PENDING_APPROVAL", "SUBMITTED"])
            accepted_proposals = [p for p in proposals if p.get("status") in ["ACCEPTED", "WON", "APPROVED"]]
            
            # Gross Revenue & Pipeline Value
            gross_revenue = sum(float(p.get("total_amount", 0.0)) for p in accepted_proposals)
            pipeline_value = sum(float(p.get("total_amount", 0.0)) * float(p.get("win_probability", 0.5)) for p in proposals if p.get("status") not in ["REJECTED", "LOST"])
            
            # Net Profit & Margins (Default target margin ~35%)
            estimated_cost = gross_revenue * 0.65
            net_profit = max(0.0, gross_revenue - estimated_cost)
            profit_margin = (net_profit / gross_revenue * 100.0) if gross_revenue > 0 else 35.0
            
            # MRR & ARR from active maintenance contracts & retainers
            active_contracts = [c for c in contracts if c.get("status") == "ACTIVE"]
            annual_contract_sum = sum(float(c.get("annual_value_usd", 0.0)) for c in active_contracts)
            arr = annual_contract_sum
            mrr = annual_contract_sum / 12.0
            
            # Client LTV
            total_clients = len(clients)
            total_client_revenue = sum(float(c.get("revenue", 0.0)) for c in clients)
            ltv = (total_client_revenue / total_clients) if total_clients > 0 else 12500.0
            
            # Win rate & conversion
            win_rate = (len(accepted_proposals) / len(proposals) * 100.0) if len(proposals) > 0 else 75.0
            conversion_rate = (qualified_ops / total_ops * 100.0) if total_ops > 0 else 60.0
            avg_deal_size = (gross_revenue / len(accepted_proposals)) if len(accepted_proposals) > 0 else 4500.0
            
            metrics = RevenueDashboardMetrics(
                new_opportunities=total_ops,
                qualified_opportunities=qualified_ops,
                proposal_waiting=waiting_proposals,
                proposal_accepted=len(accepted_proposals),
                running_projects=len([p for p in proposals if p.get("status") == "IN_EXECUTION"]),
                completed_projects=len([p for p in proposals if p.get("status") == "COMPLETED"]),
                total_revenue=round(gross_revenue, 2),
                expected_revenue=round(pipeline_value, 2),
                mrr_usd=round(mrr, 2),
                arr_usd=round(arr, 2),
                pipeline_value_usd=round(pipeline_value, 2),
                total_profit=round(net_profit, 2),
                average_profit_margin_percent=round(profit_margin, 2),
                conversion_rate_percent=round(conversion_rate, 2),
                win_rate_percent=round(win_rate, 2),
                avg_project_value=round(avg_deal_size, 2),
                customer_lifetime_value_usd=round(ltv, 2)
            )
            
            logger.info(
                "Calculated RevenueDashboardMetrics",
                gross_revenue=metrics.total_revenue,
                mrr=metrics.mrr_usd,
                profit=metrics.total_profit,
                margin=metrics.average_profit_margin_percent
            )
            return metrics

    def predict_revenue_forecast(self, current_mrr: float, pipeline_weighted_value: float, growth_rate: float = 0.08) -> Dict[str, float]:
        """Predict 30-day, 60-day, and 90-day revenue trajectories."""
        month_1 = current_mrr + (pipeline_weighted_value * 0.40)
        month_2 = month_1 * (1.0 + growth_rate)
        month_3 = month_2 * (1.0 + growth_rate)
        
        return {
            "forecast_30_days_usd": round(month_1, 2),
            "forecast_60_days_usd": round(month_2, 2),
            "forecast_90_days_usd": round(month_3, 2),
            "projected_arr_usd": round(month_3 * 12.0, 2)
        }


# Singleton Instance
revenue_engine = RevenueEngine()
