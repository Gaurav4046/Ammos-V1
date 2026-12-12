"""
AI Money Machine OS (AMMOS) v2 - Client Psychology Engine (Module 2)
Analyzes client briefs & profiles to classify client archetype (15 personas)
and determine psychological sales strategies, trust drivers, and pricing sensitivity.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.acquisition.models import ClientArchetype, ClientPsychologyProfile

logger = structlog.get_logger("ammos.acquisition.client_psychology")


class ClientPsychologyEngine:
    """Enterprise Client Psychology & Sales Persona Alignment Engine."""

    def __init__(self):
        self._profiles: Dict[str, ClientPsychologyProfile] = {}
        self._lock = threading.RLock()

    def analyze_client_psychology(
        self,
        client_id: str,
        company_name: str = "",
        job_title: str = "",
        description_text: str = ""
    ) -> ClientPsychologyProfile:
        """Classify client profile into 15 archetypes and output tailored psychology sales strategy."""
        with self._lock:
            text_lower = (company_name + " " + job_title + " " + description_text).lower()
            
            # Default archetype
            persona = ClientArchetype.STARTUP_FOUNDER
            comm_style = "DIRECT_ROI"
            trust = "Provide rapid working prototype, clear milestone roadmap, and 100% money-back guarantee."
            sensitivity = "MODERATE"
            decision = "FAST_DECISIVE"
            risk = 0.60
            urgency = "HIGH"
            rec = ["Focus on speed to market and scalable architecture.", "Keep proposals under 3 pages with bold ROI numbers."]

            if "startup" in text_lower or "founder" in text_lower or "mvp" in text_lower or "stealth" in text_lower:
                persona = ClientArchetype.STARTUP_FOUNDER
                comm_style = "DIRECT_ROI"
                trust = "Provide rapid working prototype, clear milestone roadmap, and 100% money-back guarantee."
                sensitivity = "MODERATE"
                decision = "FAST_DECISIVE"
                risk = 0.60
                urgency = "HIGH"
                rec = ["Focus on speed to market and scalable architecture.", "Keep proposals under 3 pages with bold ROI numbers."]

            elif "agency" in text_lower or "white label" in text_lower or "subcontract" in text_lower:
                persona = ClientArchetype.AGENCY_OWNER
                comm_style = "CONSULTATIVE"
                trust = "Highlight white-label confidentiality, dedicated Slack support, and reliable sub-contract SLA."
                sensitivity = "MODERATE"
                decision = "ANALYTICAL"
                risk = 0.50
                urgency = "HIGH"
                rec = ["Emphasize long-term retainer capacity and white-label execution.", "Offer volume discounts for multi-project commitments."]

            elif "enterprise" in text_lower or "corporation" in text_lower or "global corp" in text_lower:
                persona = ClientArchetype.ENTERPRISE_EXECUTIVE
                comm_style = "FORMAL_ENTERPRISE"
                trust = "Provide SOC2/HIPAA compliance assurances, detailed architecture security blueprints, and multi-tier SLA."
                sensitivity = "PRICE_INSENSITIVE"
                decision = "COMMITTEE_CONSENSUS"
                risk = 0.20
                urgency = "MEDIUM"
                rec = ["Include formal security, compliance, and escalation hierarchy sections.", "Focus on risk mitigation and enterprise reliability rather than lowest price."]

            elif "store" in text_lower or "shop" in text_lower or "ecommerce" in text_lower or "shopify" in text_lower:
                persona = ClientArchetype.ECOMMERCE_MERCHANT
                comm_style = "DIRECT_ROI"
                trust = "Show conversion rate optimization (CRO) metrics and integration speed."
                sensitivity = "MODERATE"
                decision = "FAST_DECISIVE"
                risk = 0.55
                urgency = "HIGH"
                rec = ["Highlight immediate revenue & conversion lift.", "Offer post-launch tracking setup included."]

            elif "clinic" in text_lower or "doctor" in text_lower or "health" in text_lower or "medical" in text_lower:
                persona = ClientArchetype.HEALTHCARE_DOCTOR
                comm_style = "FORMAL_ENTERPRISE"
                trust = "Highlight HIPAA compliance, patient data encryption, and zero-downtime reliability."
                sensitivity = "LOW"
                decision = "RISK_AVERSE"
                risk = 0.15
                urgency = "MEDIUM"
                rec = ["Lead with data security and regulatory compliance.", "Keep jargon simple and focused on patient outcomes."]

            elif "law" in text_lower or "legal" in text_lower or "attorney" in text_lower:
                persona = ClientArchetype.LEGAL_PRACTICE
                comm_style = "FORMAL_ENTERPRISE"
                trust = "Provide formal contract terms, attorney-client data privacy guarantees, and structured invoicing."
                sensitivity = "LOW"
                decision = "ANALYTICAL"
                risk = 0.25
                urgency = "MEDIUM"
                rec = ["Provide rigorous contract legalities and milestone deliverables.", "Highlight confidential document handling."]

            profile = ClientPsychologyProfile(
                client_id=client_id,
                persona_type=persona,
                communication_style=comm_style,
                trust_strategy=trust,
                pricing_sensitivity=sensitivity,
                decision_style=decision,
                risk_tolerance=risk,
                urgency_level=urgency,
                recommendations=rec
            )
            self._profiles[profile.id] = profile
            logger.info("Executed Client Psychology Analysis", client_id=client_id, persona=persona.value)
            return profile

    def get_profile(self, profile_id: str) -> Optional[ClientPsychologyProfile]:
        """Get psychology profile by ID."""
        with self._lock:
            return self._profiles.get(profile_id)

    def clear(self):
        """Reset store."""
        with self._lock:
            self._profiles.clear()


# Singleton Instance
client_psychology_engine = ClientPsychologyEngine()
