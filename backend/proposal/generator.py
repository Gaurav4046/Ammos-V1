"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Proposal Generator
Assembles complete 14-section ProposalDocument from requirement analysis, opportunity data, pricing engines, and templates.
"""

from typing import Dict, Any, Optional
import structlog

from backend.proposal.models import ProposalDocument
from backend.proposal.pricing import DynamicPricingEngine, NegotiationStrategyEngine
from backend.proposal.templates import (
    ProposalTemplateEngine,
    ClientIntakeManager,
    MissingInformationCollector,
    ClientQuestionGenerator
)

logger = structlog.get_logger("ammos.proposal.generator")


class ProposalGenerator:
    """Assembles comprehensive 14-section ProposalDocument."""

    def __init__(self):
        self.pricing_engine = DynamicPricingEngine()
        self.negotiation_engine = NegotiationStrategyEngine()
        self.template_engine = ProposalTemplateEngine()
        self.client_intake = ClientIntakeManager()
        self.missing_collector = MissingInformationCollector()
        self.question_generator = ClientQuestionGenerator()

    def generate_proposal_document(
        self,
        title: str,
        category: str,
        requirement_analysis: Dict[str, Any],
        opportunity_data: Optional[Dict[str, Any]] = None,
        client_id: str = "default_client",
        target_budget: Optional[float] = None
    ) -> ProposalDocument:
        """Construct complete 14-section ProposalDocument."""
        # 1. Fetch Client Intake Context
        client_context = self.client_intake.get_client_intake_context(client_id)

        # 2. Extract Scope & Effort Metrics from Requirement Analysis
        summary = requirement_analysis.get("project_summary", f"Technical proposal for {title}")
        deliverables = requirement_analysis.get("deliverables", ["Production Deliverable Codebase"])
        wbs = requirement_analysis.get("wbs", [])
        estimated_hours = requirement_analysis.get("estimated_time", 20.0)
        risk_level = requirement_analysis.get("risk_level", "LOW")
        risk_score = 0.4 if risk_level == "HIGH" else (0.6 if risk_level == "CRITICAL" else 0.2)

        # 3. Dynamic Pricing & Profit Calculation
        budget = target_budget or requirement_analysis.get("estimated_cost", 1000.0) + requirement_analysis.get("estimated_profit", 1000.0)
        if opportunity_data and not target_budget:
            budget = opportunity_data.get("estimated_budget", budget)

        pricing_info = self.pricing_engine.calculate_pricing(
            estimated_hours=estimated_hours,
            risk_score=risk_score,
            category=category,
            target_budget=budget
        )

        # 4. Generate Negotiation Tiers
        negotiation_info = self.negotiation_engine.generate_negotiation_tiers(
            standard_price=pricing_info["final_price"],
            estimated_hours=estimated_hours
        )

        # 5. Render Templates (Summary, Understanding, Assumptions, Exclusions, Terms, CTA)
        tpl = self.template_engine.render_templates(title, category, summary, client_context)

        # 6. Extract Missing Info & Questions
        questions = self.question_generator.generate_client_questions(requirement_analysis)

        # 7. Construct Milestones
        milestones = [
            {
                "phase": "Phase 1: Architecture & Foundation",
                "schedule": "Week 1",
                "payment_percent": 30,
                "amount": round(pricing_info["final_price"] * 0.30, 2)
            },
            {
                "phase": "Phase 2: Core Microservices & UI Implementation",
                "schedule": "Week 2-3",
                "payment_percent": 40,
                "amount": round(pricing_info["final_price"] * 0.40, 2)
            },
            {
                "phase": "Phase 3: QA Validation, Testing & Final Delivery",
                "schedule": "Week 4",
                "payment_percent": 30,
                "amount": round(pricing_info["final_price"] * 0.30, 2)
            }
        ]

        timeline = f"Estimated project duration: {round(estimated_hours / 8.0, 1)} business days ({round(estimated_hours, 1)} total effort hours)."

        # 8. Risk Breakdown
        risk_breakdown = {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "mitigation": "Sandboxed execution, 100% automated test coverage, and Telegram CEO approval gating."
        }

        # 9. Build 14-Section Document
        doc = ProposalDocument(
            executive_summary=tpl["executive_summary"],
            client_understanding=tpl["client_understanding"],
            scope=summary,
            deliverables=deliverables,
            milestones=milestones,
            timeline=timeline,
            pricing={
                "base_price": pricing_info["final_price"],
                "hourly_rate": pricing_info["hourly_rate_used"],
                "discount": 0.0,
                "final_price": pricing_info["final_price"],
                "negotiation_tiers": negotiation_info["tiers"]
            },
            profit={
                "estimated_cost": pricing_info["profit_metrics"]["estimated_cost"],
                "estimated_profit": pricing_info["profit_metrics"]["estimated_profit"],
                "margin_percent": pricing_info["profit_metrics"]["margin_percent"]
            },
            risk=risk_breakdown,
            assumptions=tpl["assumptions"],
            exclusions=tpl["exclusions"],
            questions=questions,
            terms=tpl["terms"],
            call_to_action=tpl["call_to_action"]
        )

        logger.info("Successfully assembled 14-section ProposalDocument", title=title, price=pricing_info["final_price"])
        return doc
