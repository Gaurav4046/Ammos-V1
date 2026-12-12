"""
AI Money Machine OS (AMMOS) v2 - Proposal Psychology Engine (Module 6)
Dynamically configures proposal tone, structure, social proof, guarantees,
and call to action based on client archetype and trust strategy.
"""

from typing import Dict, Any, List
import structlog

from backend.acquisition.models import ProposalPsychologyConfig, ClientArchetype

logger = structlog.get_logger("ammos.acquisition.proposal_psychology")


class ProposalPsychologyEngine:
    """Enterprise Proposal Psychology Alignment Engine."""

    def build_proposal_config(
        self,
        persona: ClientArchetype = ClientArchetype.STARTUP_FOUNDER,
        budget_usd: float = 5000.0,
        urgency: str = "HIGH"
    ) -> ProposalPsychologyConfig:
        """Dynamically construct psychological proposal positioning rules."""
        tone = "CONFIDENT_AUTHORITATIVE"
        structure = ["Executive Summary", "Architectural Blueprint", "ROI & Margin Matrix", "Guarantees & Risk Mitigation", "Milestones & CTA"]
        proof = "ENTERPRISE_METRICS"
        guarantees = ["100% On-Time Delivery Guarantee", "14-Day Post-Launch Support Included", "Zero Downtime Deployment"]
        cta = "Approve Proposal & Schedule Kickoff"

        if persona == ClientArchetype.ENTERPRISE_EXECUTIVE:
            tone = "CONSERVATIVE_ENTERPRISE"
            proof = "ENTERPRISE_SECURITY_CASE_STUDIES"
            guarantees.append("SOC2 Data Compliance Assurance & Full Code Ownership Transfer")
            cta = "Request Security Review & Formal Procurement Approval"

        elif persona == ClientArchetype.AGENCY_OWNER:
            tone = "CONSULTATIVE"
            proof = "WHITE_LABEL_CAPACITY_METRICS"
            guarantees = ["Strict Non-Disclosure Guarantee", "Dedicated Sub-contract Slack Channel", "Overflow Capacity Guarantee"]
            cta = "Activate White-Label Agency Retainer"

        elif persona in [ClientArchetype.LOCAL_BUSINESS, ClientArchetype.RESTAURANT_OWNER, ClientArchetype.GYM_FITNESS]:
            tone = "FRIENDLY_CONSULTATIVE"
            proof = "LOCAL_CLIENT_TESTIMONIALS"
            guarantees = ["No Technical Knowledge Required", "Complete Turnkey Management"]
            cta = "Schedule 10-Minute Phone Walkthrough"

        config = ProposalPsychologyConfig(
            tone=tone,
            structure=structure,
            social_proof_type=proof,
            guarantees=guarantees,
            call_to_action=cta
        )
        logger.info("Generated ProposalPsychologyConfig", persona=persona.value, tone=tone)
        return config


# Singleton Instance
proposal_psychology_engine = ProposalPsychologyEngine()
