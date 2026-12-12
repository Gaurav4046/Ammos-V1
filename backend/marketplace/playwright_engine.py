"""
AI Money Machine OS (AMMOS) v2 - Headless Playwright Browser Scraper Engine
Provides Chromium headless browser automation, rendered DOM extraction, and resource-safe lifecycle management.
Fails gracefully to HTTP Fallback Scraper if browser binaries are unavailable.
"""

from typing import Dict, Any, List, Optional
import time
import structlog

from backend.marketplace.anti_bot import anti_bot_engine, AntiBotPolitenessEngine
from backend.marketplace.http_scraper import http_fallback_scraper, ScrapedPageResult, HTTPFallbackScraper

logger = structlog.get_logger("ammos.marketplace.playwright_engine")

# Check Playwright Python Module Availability
try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_MODULE_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_MODULE_AVAILABLE = False


class PlaywrightScraperEngine:
    """Headless Playwright Chromium Browser Scraper Engine with lifecycle protection."""

    def __init__(self, anti_bot: Optional[AntiBotPolitenessEngine] = None, http_fallback: Optional[HTTPFallbackScraper] = None):
        self.anti_bot = anti_bot or anti_bot_engine
        self.http_fallback = http_fallback or http_fallback_scraper
        self._browser_installed: Optional[bool] = None

    def is_playwright_module_available(self) -> bool:
        """Check if Playwright Python library is imported."""
        return PLAYWRIGHT_MODULE_AVAILABLE

    async def is_browser_available(self) -> bool:
        """Check if Chromium browser binaries are installed and executable."""
        if not PLAYWRIGHT_MODULE_AVAILABLE:
            return False
        if self._browser_installed is not None:
            return self._browser_installed

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                await browser.close()
                self._browser_installed = True
                return True
        except Exception:
            self._browser_installed = False
            return False

    async def scrape_page(self, url: str, timeout_seconds: float = 15.0) -> ScrapedPageResult:
        """
        Scrape rendered page using Headless Chromium.
        If Playwright or browser binaries are unavailable, gracefully falls back to HTTP scraper.
        """
        # 1. Fallback if Playwright or binaries unavailable
        if not (await self.is_browser_available()):
            logger.info("Playwright browser binaries unavailable, executing HTTP fallback scraper", url=url)
            res = await self.http_fallback.scrape(url, timeout_seconds=timeout_seconds)
            res.engine_used = "HTTP_FALLBACK (Browser Unconnected)"
            return res

        # 2. Acquire domain politeness slot
        domain = await self.anti_bot.acquire_politeness_slot(url)
        t0 = time.time()
        user_agent = self.anti_bot.get_random_user_agent()

        playwright_obj = None
        browser = None
        context = None
        page = None

        try:
            playwright_obj = await async_playwright().start()
            browser = await playwright_obj.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]
            )
            context = await browser.new_context(
                user_agent=user_agent,
                viewport={"width": 1280, "height": 800}
            )
            page = await context.new_page()

            # Enforce navigation & DOM load timeout
            response = await page.goto(url, timeout=int(timeout_seconds * 1000), wait_until="domcontentloaded")
            status_code = response.status if response else 200
            elapsed_ms = round((time.time() - t0) * 1000.0, 2)

            if status_code in [403, 429]:
                self.anti_bot.record_rate_limit_penalty(url, status_code)
                status_label = "403_FORBIDDEN" if status_code == 403 else "429_RATE_LIMITED"
                return ScrapedPageResult(
                    url=url,
                    status=status_label,
                    status_code=status_code,
                    execution_time_ms=elapsed_ms,
                    engine_used="PLAYWRIGHT_CHROMIUM",
                    error=f"HTTP {status_code} Access Denied"
                )

            # Extract rendered DOM elements
            title = await page.title()
            body_text = await page.inner_text("body")
            
            links = await page.eval_on_selector_all(
                "a[href]",
                "els => els.map(e => ({text: e.innerText.trim(), href: e.href})).slice(0, 30)"
            )
            
            meta = await page.eval_on_selector_all(
                "meta[name]",
                "els => Object.fromEntries(els.map(e => [e.name.toLowerCase(), e.content]))"
            )

            return ScrapedPageResult(
                url=url,
                status="SUCCESS",
                status_code=status_code,
                title=title,
                content_text=body_text[:5000],
                links=links,
                meta=meta,
                execution_time_ms=elapsed_ms,
                engine_used="PLAYWRIGHT_CHROMIUM"
            )

        except Exception as exc:
            elapsed_ms = round((time.time() - t0) * 1000.0, 2)
            err_msg = str(exc)
            status_str = "TIMEOUT" if "Timeout" in err_msg else "FAILED"
            logger.warning("Playwright page scrape error", url=url, error=err_msg)
            return ScrapedPageResult(
                url=url,
                status=status_str,
                status_code=408 if "Timeout" in err_msg else 500,
                execution_time_ms=elapsed_ms,
                engine_used="PLAYWRIGHT_CHROMIUM",
                error=err_msg
            )
        finally:
            # STRICT RESOURCE CLEANUP: Close page, context, browser, and playwright instance to prevent orphan processes
            if page:
                try: await page.close()
                except Exception: pass
            if context:
                try: await context.close()
                except Exception: pass
            if browser:
                try: await browser.close()
                except Exception: pass
            if playwright_obj:
                try: await playwright_obj.stop()
                except Exception: pass

            self.anti_bot.release_politeness_slot(domain)

    def get_health(self) -> Dict[str, Any]:
        """Return Playwright Scraper Engine operational health report."""
        return {
            "playwright_module_available": PLAYWRIGHT_MODULE_AVAILABLE,
            "browser_installed": self._browser_installed if self._browser_installed is not None else "UNCHECKED",
            "telemetry": self.anti_bot.get_telemetry()
        }


# Global Default Playwright Scraper Singleton
playwright_scraper_engine = PlaywrightScraperEngine()
