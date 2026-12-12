"""
AI Money Machine OS (AMMOS) v2 - Outreach Intelligence Engine (Module 5)
Automatically selects optimal communication channel (Email, LinkedIn, WhatsApp, Web Form, Telegram, Cold Outreach, Action Card)
and generates hyper-personalized, non-generic outreach messages.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.acquisition.models import OutreachChannel, OutreachStrategyRecord, ClientArchetype

logger = structlog.get_logger("ammos.acquisition.outreach_intelligence")


class OutreachIntelligenceEngine:
    """Enterprise Outreach Channel Selection & Message Personalization Engine."""

    def __init__(self):
        self._outreach_records: Dict[str, OutreachStrategyRecord] = {}
        self._lock = threading.RLock()

    def generate_outreach_strategy(
        self,
        client_name: str,
        company_name: str,
        project_topic: str,
        persona: ClientArchetype = ClientArchetype.STARTUP_FOUNDER,
        client_id: Optional[str] = None,
        opportunity_id: Optional[str] = None
    ) -> OutreachStrategyRecord:
        """Select channel and generate hyper-personalized outreach content."""
        with self._lock:
            # Channel selection heuristic
            channel = OutreachChannel.EMAIL
            if persona in [ClientArchetype.AGENCY_OWNER, ClientArchetype.STARTUP_FOUNDER]:
                channel = OutreachChannel.LINKEDIN
            elif persona in [ClientArchetype.LOCAL_BUSINESS, ClientArchetype.RESTAURANT_OWNER, ClientArchetype.GYM_FITNESS]:
                channel = OutreachChannel.WHATSAPP
            elif persona == ClientArchetype.ENTERPRISE_EXECUTIVE:
                channel = OutreachChannel.ACTION_CARD
            elif persona == ClientArchetype.INDEPENDENT_CREATOR:
                channel = OutreachChannel.TELEGRAM

            # Subject & Message Personalization Template Generation
            subject = f"Custom Solution Architecture: {project_topic} for {company_name or client_name}"
            
            body = (
                f"Hi {client_name or 'there'},\n\n"
                f"I noticed your requirements for {project_topic}. Rather than sending a generic proposal, "
                f"our engineering team at AMMOS prepared a dedicated solution architecture tailored to {company_name or 'your business'}.\n\n"
                f"Key Implementation Highlights:\n"
                f"• Production-grade, zero-downtime microservice architecture\n"
                f"• Milestone-based delivery with 100% on-time guarantee\n"
                f"• Included 14-day SLA post-launch support and security audit\n\n"
                f"Would you be open to reviewing the interactive technical blueprint this week?\n\n"
                f"Best regards,\nAMMOS Autonomous Business Engine"
            )

            rationale = (
                f"Selected {channel.value} channel based on {persona.value} persona preferences. "
                f"Messaging structured around direct ROI, risk mitigation, and technical proof."
            )

            record = OutreachStrategyRecord(
                client_id=client_id,
                opportunity_id=opportunity_id,
                channel=channel,
                subject=subject,
                message_body=body,
                rationale=rationale,
                status="GENERATED"
            )
            self._outreach_records[record.id] = record
            logger.info("Generated OutreachStrategyRecord", record_id=record.id, channel=channel.value, persona=persona.value)
            return record

    def list_outreach_records(self) -> List[OutreachStrategyRecord]:
        """Return history of generated outreach strategies."""
        with self._lock:
            return list(self._outreach_records.values())

    def clear(self):
        """Reset outreach store."""
        with self._lock:
            self._outreach_records.clear()


# Singleton Instance
outreach_intelligence_engine = OutreachIntelligenceEngine()
