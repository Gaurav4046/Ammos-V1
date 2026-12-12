"""
AMMOS v2 - CSV Import Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class CSVImportConnector(BaseMarketplaceConnector):
    """Connector interface for Batch CSV Lead File Import."""

    @property
    def connector_id(self) -> str:
        return "csv_import"

    @property
    def connector_name(self) -> str:
        return "Batch CSV File Importer"

    @property
    def source_type(self) -> str:
        return "FILE"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        return [
            NormalizedOpportunity(
                source=self.source_type,
                provider=self.connector_id,
                title="CSV Batch Lead: SEO Audit & Content Package",
                description="Imported lead from batch CSV file dataset.",
                budget=2300.0,
                skills=["SEO", "Content Writing", "Analytics"],
                category="SEO_WORK",
                raw_metadata={"csv_file": "batch_leads_2026.csv", "row": 1},
                normalized_metadata={"connector": self.connector_id}
            )
        ]
