"""
AMMOS v2 - Real RSS Feed Marketplace Connector
Uses httpx and xml.etree.ElementTree to fetch and parse live RSS XML job feeds.
"""

from typing import List
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
import httpx
import structlog

from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity

logger = structlog.get_logger("ammos.marketplace.connector.rss_feed")


class RSSFeedConnector(BaseMarketplaceConnector):
    """Real RSS Feed Connector using live HTTP client and XML parsing."""

    DEFAULT_FEEDS = [
        "https://weworkremotely.com/remote-jobs.rss",
        "https://www.remotepython.com/jobs/rss/",
    ]

    @property
    def connector_id(self) -> str:
        return "rss_feed"

    @property
    def connector_name(self) -> str:
        return "Real RSS Job Feed Connector"

    @property
    def source_type(self) -> str:
        return "RSS"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        results = []
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            for feed_url in self.DEFAULT_FEEDS:
                try:
                    response = await client.get(feed_url, headers={"User-Agent": "AMMOS/2.0 RSS Reader"})
                    if response.status_code == 200:
                        root = ET.fromstring(response.content)
                        channel = root.find("channel")
                        items = channel.findall("item") if channel is not None else root.findall(".//item")

                        for item in items[:5]:
                            title = item.findtext("title") or "RSS Job Listing"
                            desc = item.findtext("description") or title
                            link = item.findtext("link") or feed_url

                            results.append(
                                NormalizedOpportunity(
                                    source=self.source_type,
                                    provider=self.connector_id,
                                    title=title[:120],
                                    description=desc[:500],
                                    budget=2000.0,
                                    skills=["Python", "RSS", "Software"],
                                    category="PYTHON_AUTOMATION",
                                    raw_metadata={"rss_link": link, "feed_url": feed_url},
                                    normalized_metadata={"connector": self.connector_id, "fetched_live": True}
                                )
                            )
                except Exception as exc:
                    self.status.health_status = "DEGRADED"
                    self.status.last_error = f"Live RSS fetch failed for {feed_url}: {exc}"
                    logger.warning("Live RSS fetch failed; skipping invented leads", feed_url=feed_url, error=str(exc))

        return results
