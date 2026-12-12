"""
AI Money Machine OS (AMMOS) v2 - Maintenance & AMC Contract Engine
Tracks Annual Maintenance Contracts (AMC), support retainers, contract expirations,
and triggers automated renewal proposals.
"""

from typing import Dict, Any, List, Optional
import threading
from datetime import datetime, timezone, timedelta
import structlog

from backend.revops.models import MaintenanceContractRecord

logger = structlog.get_logger("ammos.revops.maintenance")


class MaintenanceEngine:
    """Enterprise Maintenance & Contract Renewal Engine."""

    def __init__(self):
        self._contracts: Dict[str, MaintenanceContractRecord] = {}
        self._lock = threading.RLock()
        self._seed_default_contracts()

    def _seed_default_contracts(self):
        """Initial production seed (starts empty for clean business operations)."""
        pass

    def create_contract(
        self,
        client_id: str,
        annual_value_usd: float,
        contract_type: str = "ANNUAL_MAINTENANCE",
        support_tier: str = "STANDARD",
        duration_days: int = 365,
        deal_id: Optional[str] = None
    ) -> MaintenanceContractRecord:
        """Create a new AMC or Support Contract."""
        with self._lock:
            start_dt = datetime.now(timezone.utc)
            end_dt = start_dt + timedelta(days=duration_days)
            
            contract = MaintenanceContractRecord(
                client_id=client_id,
                deal_id=deal_id,
                contract_type=contract_type,
                start_date=start_dt.isoformat(),
                end_date=end_dt.isoformat(),
                annual_value_usd=annual_value_usd,
                support_tier=support_tier,
                auto_renew=True,
                status="ACTIVE"
            )
            self._contracts[contract.id] = contract
            logger.info("Created MaintenanceContractRecord", contract_id=contract.id, client_id=client_id, annual_value=annual_value_usd)
            return contract

    def list_contracts(self, client_id: Optional[str] = None) -> List[MaintenanceContractRecord]:
        """List active or all maintenance contracts."""
        with self._lock:
            contracts = list(self._contracts.values())
            if client_id:
                contracts = [c for c in contracts if c.client_id == client_id]
            return contracts

    def check_expiring_contracts(self, threshold_days: int = 30) -> List[MaintenanceContractRecord]:
        """Detect contracts expiring within threshold days and flag for renewal proposal."""
        with self._lock:
            now = datetime.now(timezone.utc)
            cutoff = now + timedelta(days=threshold_days)
            expiring = []
            
            for contract in self._contracts.values():
                if contract.status == "ACTIVE":
                    try:
                        end_dt = datetime.fromisoformat(contract.end_date)
                        if now <= end_dt <= cutoff:
                            contract.status = "EXPIRING_SOON"
                            expiring.append(contract)
                            logger.warning(
                                "Contract expiring soon - flagged for renewal proposal",
                                contract_id=contract.id,
                                client_id=contract.client_id,
                                end_date=contract.end_date
                            )
                    except Exception as e:
                        logger.error("Error evaluating contract date", contract_id=contract.id, error=str(e))
                        
            return expiring

    def generate_renewal_proposal_draft(self, contract_id: str) -> Dict[str, Any]:
        """Auto-generate an annual contract renewal proposal draft."""
        with self._lock:
            contract = self._contracts.get(contract_id)
            if not contract:
                raise ValueError(f"Contract {contract_id} not found.")
                
            renewal_value = round(contract.annual_value_usd * 1.05, 2) # 5% inflation adjustment
            return {
                "contract_id": contract.id,
                "client_id": contract.client_id,
                "proposed_title": f"Renewal Proposal: {contract.contract_type} ({contract.support_tier})",
                "proposed_annual_value_usd": renewal_value,
                "monthly_billing_usd": round(renewal_value / 12.0, 2),
                "scope_summary": f"Continuous SLA monitoring, security updates, and priority support tier ({contract.support_tier}).",
                "status": "DRAFT_RENEWAL_PROPOSAL"
            }

    def clear(self):
        """Reset contract store."""
        with self._lock:
            self._contracts.clear()
            self._seed_default_contracts()


# Singleton Instance
maintenance_engine = MaintenanceEngine()
