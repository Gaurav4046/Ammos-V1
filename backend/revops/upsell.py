"""
AI Money Machine OS (AMMOS) v2 - Upsell Intelligence Engine
Detects upsell opportunities across client accounts, recommends expansion packages,
and estimates revenue growth impact.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.revops.models import UpsellSignalRecord, ClientRecord

logger = structlog.get_logger("ammos.revops.upsell")


class UpsellEngine:
    """Automated Account Expansion & Upsell Recommendation Engine."""

    def __init__(self):
        self._signals: Dict[str, UpsellSignalRecord] = {}
        self._lock = threading.RLock()
        self._seed_default_signals()

    def _seed_default_signals(self):
        """Initial production seed (starts empty for clean business operations)."""
        pass

    def analyze_client_for_upsell(self, client: ClientRecord) -> List[UpsellSignalRecord]:
        """Scan client profile, revenue, and active projects to detect expansion signals."""
        with self._lock:
            detected_signals = []
            
            # High priority client with over $10k spend -> Enterprise Support & SLAs
            if client.revenue >= 10000.0 and client.risk < 0.3:
                sig1 = UpsellSignalRecord(
                    client_id=client.client_id,
                    signal_type="RETENTION_MILESTONE",
                    recommended_offering="24/7 SLA Priority Support & Custom Dedicated Infrastructure",
                    estimated_revenue_impact_usd=round(client.revenue * 0.40, 2),
                    confidence_score=0.92
                )
                self._signals[sig1.id] = sig1
                detected_signals.append(sig1)
                
            # Active projects expansion -> API Microservice Integration
            if len(client.projects) >= 1:
                sig2 = UpsellSignalRecord(
                    client_id=client.client_id,
                    signal_type="FEATURE_EXPANSION",
                    recommended_offering="Automated Data Analytics & AI Reporting Dashboard",
                    estimated_revenue_impact_usd=6500.0,
                    confidence_score=0.82
                )
                self._signals[sig2.id] = sig2
                detected_signals.append(sig2)
                
            logger.info("Executed client upsell scan", client_id=client.client_id, signals_found=len(detected_signals))
            return detected_signals

    def list_upsell_signals(self, client_id: Optional[str] = None) -> List[UpsellSignalRecord]:
        """List all active detected upsell signals."""
        with self._lock:
            signals = list(self._signals.values())
            if client_id:
                signals = [s for s in signals if s.client_id == client_id]
            return signals

    def clear(self):
        """Reset signal store."""
        with self._lock:
            self._signals.clear()
            self._seed_default_signals()


# Singleton Instance
upsell_engine = UpsellEngine()
