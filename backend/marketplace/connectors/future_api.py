"""
AMMOS v2 - Future API Connector Extension
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class FutureAPIConnector(BaseMarketplaceConnector):
    """Clean extensibility template for future marketplace REST/GraphQL API connections."""

    @property
    def connector_id(self) -> str:
        return "future_api"

    @property
    def connector_name(self) -> str:
        return "Future Marketplace REST/GraphQL API Connector"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: No external API endpoint configured for future_api."
        return []
