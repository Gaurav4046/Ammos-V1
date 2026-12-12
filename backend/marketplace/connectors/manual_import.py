"""
AMMOS v2 - Manual Import Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class ManualImportConnector(BaseMarketplaceConnector):
    """Connector interface for Direct Manual Lead Ingestion."""

    @property
    def connector_id(self) -> str:
        return "manual_import"

    @property
    def connector_name(self) -> str:
        return "Manual Lead Entry Connector"

    @property
    def source_type(self) -> str:
        return "MANUAL"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        return [
            NormalizedOpportunity(
                source=self.source_type,
                provider=self.connector_id,
                title="Direct Client Brief: Custom SaaS Integration",
                description="Direct lead submitted manually via executive input brief.",
                budget=4200.0,
                skills=["Python", "FastAPI", "Docker"],
                category="WEB_DEVELOPMENT",
                raw_metadata={"input_method": "manual_admin_form"},
                normalized_metadata={"connector": self.connector_id}
            )
        ]
