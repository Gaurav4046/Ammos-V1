"""
AI Money Machine OS (AMMOS) v2 - Acquisition Learning Loop Engine (Module 8)
Ingests commercial outcomes (WON, LOST, NEGOTIATED) and persists strategic recommendations
for pricing, proposal positioning, and outreach channels without modifying production code.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.acquisition.models import AcquisitionLearningLog

logger = structlog.get_logger("ammos.acquisition.learning_loop")


class AcquisitionLearningLoopEngine:
    """Enterprise Client Acquisition Learning Loop Engine."""

    def __init__(self):
        self._logs: Dict[str, AcquisitionLearningLog] = {}
        self._lock = threading.RLock()
        self._seed_default_logs()

    def _seed_default_logs(self):
        """Initial production seed (starts empty for clean business operations)."""
        pass

    def record_outcome(
        self,
        deal_id: str,
        outcome: str,
        original_pricing_usd: float,
        actual_pricing_usd: float,
        client_id: Optional[str] = None,
        notes: str = ""
    ) -> AcquisitionLearningLog:
        """Record deal outcome and store strategic learning recommendations."""
        with self._lock:
            lessons = []
            recs = []

            if outcome == "WON":
                margin_retained = (actual_pricing_usd / original_pricing_usd * 100.0) if original_pricing_usd > 0 else 100.0
                lessons.append(f"Deal won retaining {margin_retained:.1f}% of original proposal value.")
                recs.append("Replicate proposal structure and channel outreach strategy for similar client archetypes.")
            elif outcome == "LOST":
                lessons.append("Deal lost. Price positioning or response delay likely factor.")
                recs.append("Review competitor pricing benchmarks and reduce proposal turnaround time below 4 hours.")
            elif outcome == "NEGOTIATED":
                lessons.append("Client negotiated price downwards.")
                recs.append("Offer scope reduction or milestone adjustments instead of direct price concessions.")

            if notes:
                lessons.append(notes)

            log_entry = AcquisitionLearningLog(
                deal_id=deal_id,
                client_id=client_id,
                outcome=outcome,
                original_pricing_usd=original_pricing_usd,
                actual_pricing_usd=actual_pricing_usd,
                lessons_learned=lessons,
                strategic_recommendations=recs
            )
            self._logs[log_entry.id] = log_entry
            logger.info("Recorded Acquisition Learning Log", log_id=log_entry.id, outcome=outcome, deal_id=deal_id)
            return log_entry

    def list_learning_logs(self) -> List[AcquisitionLearningLog]:
        """List strategic acquisition learning logs."""
        with self._lock:
            return list(self._logs.values())

    def clear(self):
        """Reset learning store."""
        with self._lock:
            self._logs.clear()
            self._seed_default_logs()


# Singleton Instance
acquisition_learning_loop_engine = AcquisitionLearningLoopEngine()
