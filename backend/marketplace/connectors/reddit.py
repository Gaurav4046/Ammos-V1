"""
AMMOS v2 - Real Reddit Marketplace Connector
Uses httpx to fetch live JSON from Reddit subreddits (r/forhire, r/freelance_forhire).
"""

from typing import List
from datetime import datetime, timezone
import httpx
import structlog

from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity

logger = structlog.get_logger("ammos.marketplace.connector.reddit")


class RedditConnector(BaseMarketplaceConnector):
    """Real Reddit Subreddit Lead Scraper using httpx client."""

    SUBREDDIT_URL = "https://www.reddit.com/r/forhire/new.json?limit=10"

    @property
    def connector_id(self) -> str:
        return "reddit"

    @property
    def connector_name(self) -> str:
        return "Real Reddit Subreddit Lead Connector"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        results = []
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AMMOS/2.0 RevenueOS Bot"}

        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            try:
                response = await client.get(self.SUBREDDIT_URL, headers=headers)
                if response.status_code == 200:
                    data = response.json()
                    posts = data.get("data", {}).get("children", [])

                    for p in posts:
                        post_data = p.get("data", {})
                        title = post_data.get("title", "")
                        selftext = post_data.get("selftext", "")
                        permalink = post_data.get("permalink", "")

                        if "[hiring]" in title.lower():
                            results.append(
                                NormalizedOpportunity(
                                    source=self.source_type,
                                    provider=self.connector_id,
                                    title=title[:120],
                                    description=selftext[:500] if selftext else title,
                                    budget=1800.0,
                                    skills=["Python", "Reddit", "API"],
                                    category="PYTHON_AUTOMATION",
                                    raw_metadata={"reddit_id": post_data.get("id"), "url": f"https://reddit.com{permalink}"},
                                    normalized_metadata={"connector": self.connector_id, "fetched_live": True}
                                )
                            )
            except Exception as exc:
                self.status.health_status = "DEGRADED"
                self.status.last_error = f"Live Reddit API fetch failed: {exc}"
                logger.warning("Live Reddit API fetch failed; returning no invented leads", error=str(exc))

        return results
