"""
AI Money Machine OS (AMMOS) v2 - Phase 5 Action Card System
Generates copy-button-ready Action Cards for manual platform submission steps (e.g. Upwork, Fiverr, Freelancer).
"""

from typing import Dict, Any, List, Optional
import uuid
from pydantic import BaseModel, Field


class ActionCard(BaseModel):
    """Action Card for manual platform proposal submission."""
    id: str = Field(default_factory=lambda: f"card_{uuid.uuid4().hex[:12]}")
    platform: str = Field(description="Target platform name (e.g. Upwork, Fiverr, Freelancer)")
    url: str = Field(description="Target job/proposal URL")
    fields: Dict[str, str] = Field(default_factory=dict, description="Form input field mappings")
    proposal: str = Field(description="Formatted proposal text")
    message: str = Field(description="Initial client greeting/intro message")
    checklist: List[str] = Field(default_factory=list, description="Pre-submission compliance checklist")
    copy_button_ready_text: str = Field(description="Raw formatted text for 1-click clipboard copy")
    expected_result: str = Field(description="Target business result or response expectation")


class ActionCardGenerator:
    """Generates Action Cards whenever third-party platform API rules prevent direct automated submission."""

    def generate_card(
        self,
        platform: str,
        job_url: str,
        proposal_title: str,
        proposal_text: str,
        target_price: float
    ) -> ActionCard:
        """Create a complete copy-button-ready Action Card."""
        intro_msg = f"Hi! I reviewed your project '{proposal_title}' and prepared a technical delivery proposal."

        copy_text = f"""PROPOSAL FOR: {proposal_title}
TARGET BUDGET: ${target_price:.2f}

MESSAGE:
{intro_msg}

EXECUTIVE PROPOSAL:
{proposal_text[:800]}...

TERMS & DELIVERABLES:
1. Complete Architecture & Code Delivery
2. QA Validation Test Suite
3. Cloud Staging Deployment & Documentation
"""

        checklist = [
            f"Verify job listing is active at {job_url}",
            f"Set proposal bid amount to ${target_price:.2f}",
            "Attach portfolio case study artifacts from AMMOS output folder",
            "Submit proposal and monitor for client response"
        ]

        fields = {
            "bid_amount": f"${target_price:.2f}",
            "delivery_time": "5 days",
            "cover_letter": proposal_text[:1000]
        }

        return ActionCard(
            platform=platform,
            url=job_url,
            fields=fields,
            proposal=proposal_text,
            message=intro_msg,
            checklist=checklist,
            copy_button_ready_text=copy_text,
            expected_result="Client interview invitation or direct contract offer within 48 hours."
        )


# Global Singleton Generator
action_card_generator = ActionCardGenerator()
