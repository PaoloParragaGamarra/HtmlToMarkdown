"""
Browser-based web page fetching using Playwright.
Renders JavaScript before capturing HTML content.
"""

from typing import Optional
import time

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class BrowserFetcher:
    """
    Fetches web pages using a headless browser to render JavaScript.
    Use this for pages with dynamic content that isn't in the initial HTML.
    """

    def __init__(
        self,
        timeout: int = 30000,  # milliseconds
        wait_for_idle: bool = True,
        wait_time: int = 2000,  # additional wait time in ms after load
        headless: bool = True,
    ):
        """
        Initialize the browser fetcher.

        Args:
            timeout: Page load timeout in milliseconds.
            wait_for_idle: Wait for network to be idle before capturing.
            wait_time: Additional time to wait after page load (for JS rendering).
            headless: Run browser in headless mode.
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError(
                "Playwright is not installed. Install it with: pip install playwright && playwright install chromium"
            )
        
        self.timeout = timeout
        self.wait_for_idle = wait_for_idle
        self.wait_time = wait_time
        self.headless = headless

    def fetch(self, url: str) -> str:
        """
        Fetch the fully-rendered HTML content from a URL.

        Args:
            url: The URL to fetch.

        Returns:
            The rendered HTML content as a string.

        Raises:
            ValueError: If the URL is invalid.
            PlaywrightTimeout: If the page load times out.
        """
        if not url or not url.startswith(("http://", "https://")):
            raise ValueError(f"Invalid URL: {url}")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080},
            )
            
            page = context.new_page()
            
            try:
                # Navigate to page
                if self.wait_for_idle:
                    page.goto(url, timeout=self.timeout, wait_until="networkidle")
                else:
                    page.goto(url, timeout=self.timeout, wait_until="domcontentloaded")
                
                # Additional wait for any remaining JS execution
                if self.wait_time > 0:
                    page.wait_for_timeout(self.wait_time)
                
                # Get the fully rendered HTML
                html = page.content()
                
                return html
                
            finally:
                context.close()
                browser.close()

    def fetch_with_scroll(self, url: str, scroll_count: int = 3) -> str:
        """
        Fetch page content after scrolling (useful for lazy-loaded content).

        Args:
            url: The URL to fetch.
            scroll_count: Number of times to scroll down.

        Returns:
            The rendered HTML content as a string.
        """
        if not url or not url.startswith(("http://", "https://")):
            raise ValueError(f"Invalid URL: {url}")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080},
            )
            
            page = context.new_page()
            
            try:
                page.goto(url, timeout=self.timeout, wait_until="networkidle")
                
                # Scroll to load lazy content
                for _ in range(scroll_count):
                    page.evaluate("window.scrollBy(0, window.innerHeight)")
                    page.wait_for_timeout(500)
                
                # Scroll back to top
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(self.wait_time)
                
                html = page.content()
                return html
                
            finally:
                context.close()
                browser.close()
