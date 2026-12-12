"""
AI Money Machine OS (AMMOS) v2 - Headless Playwright Scraping & Anti-Bot Infrastructure Test Suite
Verifies Playwright browser abstraction, HTTP fallback scraper, domain rate limiting,
403/429 handling, politeness concurrency semaphores, title/text/link extraction, and connector regression.
"""

from typing import Dict, Any
import asyncio
import pytest

from backend.marketplace.anti_bot import AntiBotPolitenessEngine, ProxyConfig
from backend.marketplace.http_scraper import HTTPFallbackScraper, ScrapedPageResult
from backend.marketplace.playwright_engine import PlaywrightScraperEngine
from backend.marketplace.connectors.website_scraper import WebsiteScraperConnector


def test_anti_bot_politeness_domain_extraction_and_user_agent():
    """Verify domain extraction and realistic user agent randomization."""
    engine = AntiBotPolitenessEngine()

    domain = engine.extract_domain("https://jobs.upwork.com/freelance-jobs")
    assert domain == "jobs.upwork.com"

    domain_invalid = engine.extract_domain("not_a_valid_url")
    assert domain_invalid == "default"

    ua = engine.get_random_user_agent()
    assert "Mozilla" in ua


@pytest.mark.asyncio
async def test_anti_bot_domain_concurrency_and_rate_limiting():
    """Verify politeness slot acquisition enforces domain concurrency semaphores."""
    engine = AntiBotPolitenessEngine(min_delay_seconds=0.01, max_delay_seconds=0.05, max_concurrency_per_domain=2)
    target_url = "https://example-marketplace.com/jobs"

    # Acquire 2 concurrency slots
    d1 = await engine.acquire_politeness_slot(target_url)
    d2 = await engine.acquire_politeness_slot(target_url)
    assert d1 == "example-marketplace.com"
    assert d2 == "example-marketplace.com"

    # 3rd acquisition would block if not released
    engine.release_politeness_slot(d1)
    d3 = await engine.acquire_politeness_slot(target_url)
    assert d3 == "example-marketplace.com"

    engine.release_politeness_slot(d2)
    engine.release_politeness_slot(d3)


def test_403_429_rate_limit_penalty_recording():
    """Verify 403 / 429 status code handling records domain backoff penalty."""
    engine = AntiBotPolitenessEngine()
    target_url = "https://blocked-site.com/rfp"

    engine.record_rate_limit_penalty(target_url, status_code=429, penalty_seconds=2.0)
    domain = engine.extract_domain(target_url)
    assert domain in engine._domain_backoff_until


def test_proxy_configuration_sanitization():
    """Verify proxy configuration status hides passwords and tokens."""
    # Unconnected Proxy
    p_off = ProxyConfig(enabled=False)
    assert p_off.get_sanitized_status()["status"] == "NOT CONNECTED"

    # Connected Proxy with Auth
    p_on = ProxyConfig(enabled=True, server="http://user:secretPass123@proxy.brightdata.com:8080")
    status = p_on.get_sanitized_status()
    assert status["status"] == "CONNECTED"
    assert "secretPass123" not in str(status)
    assert status["server"] == "proxy.brightdata.com:8080"


def test_http_fallback_html_parsing():
    """Verify HTTP fallback HTML parser extracts title, body text, links, and meta tags."""
    scraper = HTTPFallbackScraper()
    sample_html = """<!DOCTYPE html>
<html>
<head>
    <title>E-commerce Web App RFP</title>
    <meta name="category" content="SOFTWARE_DEV">
</head>
<body>
    <h1>Project Requirements</h1>
    <p>Looking for a senior React & Next.js agency team to build an e-commerce platform.</p>
    <a href="https://example.com/apply">Apply Now</a>
    <script>var x = 10;</script>
</body>
</html>"""

    parsed = scraper.parse_html_elements(sample_html)
    assert parsed["title"] == "E-commerce Web App RFP"
    assert "senior React & Next.js agency team" in parsed["text"]
    assert "var x = 10" not in parsed["text"]  # Script tag stripped
    assert len(parsed["links"]) == 1
    assert parsed["links"][0]["href"] == "https://example.com/apply"
    assert parsed["meta"].get("category") == "SOFTWARE_DEV"


@pytest.mark.asyncio
async def test_playwright_engine_fallback_when_browser_unconnected():
    """Verify PlaywrightScraperEngine falls back to HTTP scraper when browser binaries are unavailable."""
    engine = PlaywrightScraperEngine()
    # Force browser availability to False
    engine._browser_installed = False

    # Scrape target URL
    result = await engine.scrape_page("https://agency-client.com/rfp", timeout_seconds=5.0)

    assert isinstance(result, ScrapedPageResult)
    assert "HTTP_FALLBACK" in result.engine_used
    assert isinstance(result.status_code, int)



@pytest.mark.asyncio
async def test_website_scraper_connector_integration():
    """Verify WebsiteScraperConnector utilizes scraper engine to return normalized opportunities."""
    connector = WebsiteScraperConnector()
    opps = await connector.fetch_opportunities()

    assert len(opps) == 1
    opp = opps[0]
    assert opp.provider == "website_scraper"
    assert opp.source == "SCRAPER"
    assert "raw_metadata" in opp.model_dump()
    assert "engine_used" in opp.raw_metadata
