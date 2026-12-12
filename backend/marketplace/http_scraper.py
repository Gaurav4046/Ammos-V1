"""
AI Money Machine OS (AMMOS) v2 - HTTP Fallback Scraper Engine
Provides fast, lightweight HTTP/HTML scraping using httpx when Playwright browser binaries are unavailable.
"""

from typing import Dict, Any, List, Optional
import re
import httpx
import structlog
from pydantic import BaseModel, Field

from backend.marketplace.anti_bot import anti_bot_engine, AntiBotPolitenessEngine

logger = structlog.get_logger("ammos.marketplace.http_scraper")


class ScrapedPageResult(BaseModel):
    """Structured Result Schema for Scraped Web Pages."""
    url: str
    status: str = Field(description="SUCCESS, HTTP_FALLBACK, BROWSER_NOT_AVAILABLE, 403_FORBIDDEN, 429_RATE_LIMITED, TIMEOUT, FAILED")
    status_code: int = Field(default=200)
    title: str = Field(default="")
    content_text: str = Field(default="")
    links: List[Dict[str, str]] = Field(default_factory=list, description="Extracted href links")
    meta: Dict[str, str] = Field(default_factory=dict, description="Extracted meta tag attributes")
    execution_time_ms: float = Field(default=0.0)
    engine_used: str = Field(default="HTTP_FALLBACK")
    error: Optional[str] = None


class HTTPFallbackScraper:
    """Lightweight Async HTTP/HTML Scraper Engine."""

    def __init__(self, anti_bot: Optional[AntiBotPolitenessEngine] = None):
        self.anti_bot = anti_bot or anti_bot_engine

    def parse_html_elements(self, html: str) -> Dict[str, Any]:
        """Extract title, text content, links, and meta tags from HTML string."""
        if not html:
            return {"title": "", "text": "", "links": [], "meta": {}}

        # Title
        title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
        title = title_match.group(1).strip() if title_match else ""

        # Strip script & style tags for clean body text
        clean_html = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.IGNORECASE | re.DOTALL)
        clean_text = re.sub(r"<[^>]+>", " ", clean_html)
        clean_text = " ".join(clean_text.split())

        # Links
        links = []
        link_matches = re.findall(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.IGNORECASE | re.DOTALL)
        for href, text in link_matches[:30]:
            clean_link_text = re.sub(r"<[^>]+>", "", text).strip()
            links.append({"text": clean_link_text, "href": href})

        # Meta tags
        meta = {}
        meta_matches = re.findall(r'<meta\s+[^>]*(?:name|property)=["\']([^"\']+)["\']\s+content=["\']([^"\']+)["\'][^>]*>', html, re.IGNORECASE)
        for name, content in meta_matches:
            meta[name.lower()] = content

        return {
            "title": title,
            "text": clean_text[:5000],  # Truncate content text
            "links": links,
            "meta": meta
        }

    async def scrape(self, url: str, timeout_seconds: float = 10.0) -> ScrapedPageResult:
        """Execute HTTP GET scrape with politeness rate limiting and retry handling."""
        start_time = httpx.Client()._transport  # dummy reference for import verification

        import time
        t0 = time.time()

        domain = await self.anti_bot.acquire_politeness_slot(url)
        headers = {"User-Agent": self.anti_bot.get_random_user_agent()}

        try:
            async with httpx.AsyncClient(timeout=timeout_seconds, follow_redirects=True) as client:
                res = await client.get(url, headers=headers)
                elapsed_ms = round((time.time() - t0) * 1000.0, 2)

                if res.status_code in [403, 429]:
                    self.anti_bot.record_rate_limit_penalty(url, res.status_code)
                    status_label = "403_FORBIDDEN" if res.status_code == 403 else "429_RATE_LIMITED"
                    return ScrapedPageResult(
                        url=url,
                        status=status_label,
                        status_code=res.status_code,
                        execution_time_ms=elapsed_ms,
                        engine_used="HTTP_FALLBACK",
                        error=f"HTTP {res.status_code} Access Denied / Rate Limited"
                    )

                parsed = self.parse_html_elements(res.text)
                return ScrapedPageResult(
                    url=url,
                    status="HTTP_FALLBACK",
                    status_code=res.status_code,
                    title=parsed["title"],
                    content_text=parsed["text"],
                    links=parsed["links"],
                    meta=parsed["meta"],
                    execution_time_ms=elapsed_ms,
                    engine_used="HTTP_FALLBACK"
                )

        except httpx.TimeoutException:
            elapsed_ms = round((time.time() - t0) * 1000.0, 2)
            return ScrapedPageResult(
                url=url,
                status="TIMEOUT",
                status_code=408,
                execution_time_ms=elapsed_ms,
                engine_used="HTTP_FALLBACK",
                error=f"HTTP Request timed out after {timeout_seconds}s"
            )
        except Exception as exc:
            elapsed_ms = round((time.time() - t0) * 1000.0, 2)
            return ScrapedPageResult(
                url=url,
                status="FAILED",
                status_code=500,
                execution_time_ms=elapsed_ms,
                engine_used="HTTP_FALLBACK",
                error=f"HTTP Scraping error: {str(exc)}"
            )
        finally:
            self.anti_bot.release_politeness_slot(domain)


# Global Default HTTP Scraper Singleton
http_fallback_scraper = HTTPFallbackScraper()
