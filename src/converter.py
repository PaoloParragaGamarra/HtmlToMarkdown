"""
Main conversion module - HTML to Markdown.
"""

from markdownify import markdownify as md, MarkdownConverter as BaseMarkdownConverter
from typing import Optional, List, Dict
from bs4 import BeautifulSoup

from .fetcher import Fetcher
from .parser import Parser


class CustomMarkdownConverter(BaseMarkdownConverter):
    """Custom markdown converter with improved handling of certain elements."""

    def convert_pre(self, el, text, convert_as_inline):
        """Handle pre/code blocks with language detection."""
        code = el.find("code")
        language = ""

        if code:
            # Try to detect language from class
            classes = code.get("class", [])
            for cls in classes:
                if cls.startswith(("language-", "lang-", "highlight-")):
                    language = cls.split("-", 1)[1]
                    break
                elif cls in ("python", "javascript", "java", "cpp", "c", "html", "css", "bash", "json", "xml"):
                    language = cls
                    break

        code_text = el.get_text()
        return f"\n```{language}\n{code_text}\n```\n"


class Converter:
    """
    Main converter class for transforming web pages to Markdown.
    """

    def __init__(
        self,
        strip_tags: Optional[List[str]] = None,
        strip_navigation: bool = True,
        extract_main_content: bool = False,
        include_images: bool = True,
        include_links: bool = True,
        heading_style: str = "atx",  # "atx" (#) or "setext" (underline)
        bullets: str = "-",  # "-", "*", or "+"
        code_language: str = "",
        wrap_width: int = 0,  # 0 = no wrapping
    ):
        """
        Initialize the converter.

        Args:
            strip_tags: HTML tags to remove before conversion.
            strip_navigation: Remove nav, header, footer, aside elements.
            extract_main_content: Use readability to extract main content.
            include_images: Include images in output.
            include_links: Include links in output.
            heading_style: Style for headings ("atx" or "setext").
            bullets: Bullet character for unordered lists.
            code_language: Default language for code blocks.
            wrap_width: Line wrap width (0 for no wrapping).
        """
        self.strip_tags = strip_tags or []
        self.strip_navigation = strip_navigation
        self.extract_main_content = extract_main_content
        self.include_images = include_images
        self.include_links = include_links
        self.heading_style = heading_style
        self.bullets = bullets
        self.code_language = code_language
        self.wrap_width = wrap_width

    def convert_url(
        self,
        url: str,
        include_title: bool = True,
        timeout: int = 30,
        use_browser: bool = False,
        wait_time: int = 2000,
    ) -> str:
        """
        Convert a web page URL to Markdown.

        Args:
            url: The URL to convert.
            include_title: Include page title as H1 at the top.
            timeout: Request timeout in seconds.
            use_browser: Use headless browser to render JavaScript content.
            wait_time: Time to wait for JS rendering (ms) when using browser.

        Returns:
            Markdown string.
        """
        if use_browser:
            # Use Playwright for JavaScript-rendered content
            from .browser_fetcher import BrowserFetcher
            fetcher = BrowserFetcher(
                timeout=timeout * 1000,  # Convert to milliseconds
                wait_time=wait_time,
            )
            html = fetcher.fetch(url)
        else:
            # Use simple HTTP request
            with Fetcher(timeout=timeout) as fetcher:
                html = fetcher.fetch(url)

        return self.convert_html(html, base_url=url, include_title=include_title)

    def convert_html(
        self,
        html: str,
        base_url: Optional[str] = None,
        include_title: bool = True,
    ) -> str:
        """
        Convert HTML string to Markdown.

        Args:
            html: HTML content to convert.
            base_url: Base URL for resolving relative links.
            include_title: Include page title as H1 at the top.

        Returns:
            Markdown string.
        """
        # Parse and clean HTML
        parser = Parser(
            strip_tags=self.strip_tags,
            strip_navigation=self.strip_navigation,
            extract_main_content=self.extract_main_content,
            base_url=base_url,
        )

        soup = parser.parse(html)
        title = parser.get_title(soup) if include_title else None
        body_html = parser.get_body_html(soup)

        # Convert to Markdown
        markdown = self._to_markdown(body_html)

        # Clean up the output
        markdown = self._cleanup_markdown(markdown)

        # Add title if available
        if title:
            markdown = f"# {title}\n\n{markdown}"

        return markdown

    def _to_markdown(self, html: str) -> str:
        """Convert HTML to Markdown using markdownify."""
        # Build conversion options
        strip = []
        if not self.include_images:
            strip.append("img")
        if not self.include_links:
            strip.append("a")

        markdown = md(
            html,
            heading_style=self.heading_style,
            bullets=self.bullets,
            strip=strip if strip else None,
            code_language=self.code_language,
            wrap=True if self.wrap_width > 0 else False,
            wrap_width=self.wrap_width if self.wrap_width > 0 else 80,
        )

        return markdown

    def _cleanup_markdown(self, markdown: str) -> str:
        """Clean up the generated Markdown."""
        lines = markdown.split("\n")
        cleaned_lines = []
        prev_blank = False

        for line in lines:
            # Remove trailing whitespace
            line = line.rstrip()

            # Collapse multiple blank lines into one
            is_blank = len(line) == 0
            if is_blank and prev_blank:
                continue

            cleaned_lines.append(line)
            prev_blank = is_blank

        # Join and strip leading/trailing blank lines
        result = "\n".join(cleaned_lines).strip()

        # Ensure single newline at end
        return result + "\n"


# Convenience functions for simple usage
def convert_url(url: str, use_browser: bool = False, wait_time: int = 2000, **kwargs) -> str:
    """
    Convert a URL to Markdown.

    Args:
        url: The URL to convert.
        use_browser: Use headless browser to render JavaScript content.
        wait_time: Time to wait for JS rendering (ms) when using browser.
        **kwargs: Additional arguments passed to Converter.

    Returns:
        Markdown string.
    """
    # Extract convert_url specific args
    include_title = kwargs.pop("include_title", True)
    timeout = kwargs.pop("timeout", 30)
    
    converter = Converter(**kwargs)
    return converter.convert_url(
        url, 
        include_title=include_title, 
        timeout=timeout,
        use_browser=use_browser,
        wait_time=wait_time,
    )


def convert_html(html: str, base_url: Optional[str] = None, include_title: bool = True, **kwargs) -> str:
    """
    Convert HTML to Markdown.

    Args:
        html: HTML string to convert.
        base_url: Base URL for resolving relative links.
        include_title: Include page title as H1 at the top.
        **kwargs: Additional arguments passed to Converter.

    Returns:
        Markdown string.
    """
    converter = Converter(**kwargs)
    return converter.convert_html(html, base_url=base_url, include_title=include_title)
