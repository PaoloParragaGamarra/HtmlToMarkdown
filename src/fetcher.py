"""
Web page fetching module.
"""

import requests
from typing import Optional, Dict


class Fetcher:
    """Handles fetching web pages with proper headers and error handling."""

    DEFAULT_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }

    def __init__(
        self,
        timeout: int = 30,
        headers: Optional[Dict[str, str]] = None,
        verify_ssl: bool = True,
    ):
        """
        Initialize the fetcher.

        Args:
            timeout: Request timeout in seconds.
            headers: Custom headers to use (merged with defaults).
            verify_ssl: Whether to verify SSL certificates.
        """
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.headers = {**self.DEFAULT_HEADERS, **(headers or {})}
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def fetch(self, url: str) -> str:
        """
        Fetch the HTML content from a URL.

        Args:
            url: The URL to fetch.

        Returns:
            The HTML content as a string.

        Raises:
            requests.RequestException: If the request fails.
            ValueError: If the URL is invalid or response is not HTML.
        """
        if not url or not url.startswith(("http://", "https://")):
            raise ValueError(f"Invalid URL: {url}")

        response = self.session.get(
            url,
            timeout=self.timeout,
            verify=self.verify_ssl,
            allow_redirects=True,
        )
        response.raise_for_status()

        # Check content type
        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type and "application/xhtml" not in content_type:
            raise ValueError(f"URL does not return HTML content: {content_type}")

        # Handle encoding - prefer UTF-8, fall back to apparent encoding
        if response.apparent_encoding:
            response.encoding = response.apparent_encoding
        else:
            response.encoding = "utf-8"
        
        # If apparent encoding detection failed or gave wrong results, try UTF-8 first
        try:
            # Try to decode as UTF-8 first (most common for web pages)
            return response.content.decode("utf-8")
        except UnicodeDecodeError:
            # Fall back to detected encoding
            return response.text

    def close(self):
        """Close the session."""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
