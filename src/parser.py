"""
HTML parsing and cleaning module.
"""

from bs4 import BeautifulSoup
from typing import List, Optional
from urllib.parse import urljoin, urlparse

try:
    from readability import Document
    READABILITY_AVAILABLE = True
except ImportError:
    READABILITY_AVAILABLE = False


class Parser:
    """Handles HTML parsing, cleaning, and content extraction."""

    # Tags to remove by default (they don't contribute to main content)
    DEFAULT_STRIP_TAGS = [
        "script",
        "style",
        "noscript",
        "iframe",
        "svg",
        "canvas",
        "video",
        "audio",
        "form",
        "input",
        "button",
        "select",
        "textarea",
    ]

    # Tags commonly used for navigation/chrome (optional removal)
    # Note: Some sites misuse these tags, so we need to be careful
    NAVIGATION_TAGS = ["header", "footer", "aside"]  # Removed "nav" - too many sites misuse it

    def __init__(
        self,
        strip_tags: Optional[List[str]] = None,
        strip_navigation: bool = False,
        extract_main_content: bool = False,
        base_url: Optional[str] = None,
    ):
        """
        Initialize the parser.

        Args:
            strip_tags: Additional tags to remove from HTML.
            strip_navigation: Whether to remove nav, header, footer, aside.
            extract_main_content: Use readability to extract main article content.
            base_url: Base URL for converting relative links to absolute.
        """
        self.strip_tags = self.DEFAULT_STRIP_TAGS.copy()
        if strip_tags:
            self.strip_tags.extend(strip_tags)
        if strip_navigation:
            self.strip_tags.extend(self.NAVIGATION_TAGS)

        self.extract_main_content = extract_main_content
        self.base_url = base_url

    def parse(self, html: str) -> BeautifulSoup:
        """
        Parse and clean HTML content.

        Args:
            html: Raw HTML string.

        Returns:
            Cleaned BeautifulSoup object.
        """
        # Extract main content if requested and readability is available
        if self.extract_main_content and READABILITY_AVAILABLE:
            doc = Document(html)
            html = doc.summary()

        # Parse with lxml
        soup = BeautifulSoup(html, "lxml")

        # Remove unwanted tags
        self._remove_tags(soup)

        # Remove comments
        self._remove_comments(soup)

        # Normalize code blocks (handle nested pre, div-based line structure, etc.)
        self._normalize_code_blocks(soup)

        # Clean up headings (remove "Link to this heading" anchors, etc.)
        self._cleanup_headings(soup)

        # Convert relative URLs to absolute
        if self.base_url:
            self._fix_urls(soup)

        # Note: Skipping empty tag removal as it can be too aggressive
        # and remove valid content containers
        # self._remove_empty_tags(soup)

        return soup

    def _remove_tags(self, soup: BeautifulSoup) -> None:
        """Remove unwanted tags from the soup."""
        for tag in self.strip_tags:
            for element in soup.find_all(tag):
                element.decompose()

    def _remove_comments(self, soup: BeautifulSoup) -> None:
        """Remove HTML comments."""
        from bs4 import Comment
        for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
            comment.extract()

    def _normalize_code_blocks(self, soup: BeautifulSoup) -> None:
        """
        Normalize code blocks to ensure clean conversion to markdown.
        Handles:
        - Nested <pre><pre> tags
        - Code split across <div class="token-line"> elements
        - Syntax highlighted <span> elements
        """
        # Handle nested pre tags (e.g., <pre><pre>...</pre></pre>)
        for pre in soup.find_all("pre"):
            nested_pre = pre.find("pre")
            if nested_pre:
                # Replace outer pre with inner pre's content
                pre.replace_with(nested_pre)
        
        # Re-find all pre tags after denesting
        for pre in soup.find_all("pre"):
            # Detect language from class
            language = ""
            classes = pre.get("class", [])
            for cls in classes:
                if isinstance(cls, str):
                    if "language-" in cls:
                        language = cls.replace("language-", "").split()[0]
                        break
                    elif "lang-" in cls:
                        language = cls.replace("lang-", "").split()[0]
                        break
            
            # Check for code tag with language
            code_tag = pre.find("code")
            if code_tag and not language:
                code_classes = code_tag.get("class", [])
                for cls in code_classes:
                    if isinstance(cls, str):
                        if "language-" in cls:
                            language = cls.replace("language-", "").split()[0]
                            break
                        elif "lang-" in cls:
                            language = cls.replace("lang-", "").split()[0]
                            break
            
            # Check if code is split across div.token-line elements
            token_lines = pre.find_all("div", class_=lambda x: x and "token-line" in str(x))
            if token_lines:
                # Extract text from each line and join with newlines
                lines = []
                for line_div in token_lines:
                    line_text = line_div.get_text()
                    lines.append(line_text)
                code_text = "\n".join(lines)
            else:
                # Get text normally, but strip extra whitespace
                code_text = pre.get_text()
            
            # Clean up the code text
            # Remove leading/trailing blank lines but preserve internal structure
            code_lines = code_text.split("\n")
            
            # Strip trailing whitespace from each line
            code_lines = [line.rstrip() for line in code_lines]
            
            # Remove leading and trailing empty lines
            while code_lines and not code_lines[0].strip():
                code_lines.pop(0)
            while code_lines and not code_lines[-1].strip():
                code_lines.pop()
            
            code_text = "\n".join(code_lines)
            
            # Create a clean pre > code structure
            pre.clear()
            new_code = soup.new_tag("code")
            if language:
                new_code["class"] = [f"language-{language}"]
            new_code.string = code_text
            pre.append(new_code)

    def _cleanup_headings(self, soup: BeautifulSoup) -> None:
        """
        Clean up headings by removing anchor link text like 'Link to this heading'.
        """
        for heading in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
            # Find and remove "Link to this heading" spans or similar
            for span in heading.find_all("span"):
                text = span.get_text(strip=True).lower()
                if "link to this" in text or "anchor" in text or "permalink" in text:
                    span.decompose()
            
            # Remove link icons (usually SVG inside anchor tags)
            for svg in heading.find_all("svg"):
                svg.decompose()
            
            # If heading has an anchor link wrapping it, unwrap it but keep the text
            for a in heading.find_all("a"):
                # Check if this is just an anchor link (for heading permalink)
                href = a.get("href", "")
                if href.startswith("#"):
                    # This is likely a permalink anchor, unwrap it
                    a.unwrap()

    def _fix_urls(self, soup: BeautifulSoup) -> None:
        """Convert relative URLs to absolute URLs."""
        # Fix links
        for tag in soup.find_all("a", href=True):
            tag["href"] = urljoin(self.base_url, tag["href"])

        # Fix images
        for tag in soup.find_all("img", src=True):
            tag["src"] = urljoin(self.base_url, tag["src"])

        # Fix srcset
        for tag in soup.find_all(srcset=True):
            srcset_parts = []
            for part in tag["srcset"].split(","):
                part = part.strip()
                if part:
                    url_parts = part.split()
                    if url_parts:
                        url_parts[0] = urljoin(self.base_url, url_parts[0])
                        srcset_parts.append(" ".join(url_parts))
            tag["srcset"] = ", ".join(srcset_parts)

    def _remove_empty_tags(self, soup: BeautifulSoup) -> None:
        """Remove tags that have no content (but be conservative to avoid removing valid content)."""
        # Tags that should be kept even if empty
        keep_empty = {"br", "hr", "img", "input", "meta", "link", "source", "track", "wbr", "area", "base", "col", "embed", "param"}
        
        # Tags that commonly contain content and should not be removed even if they appear "empty"
        # (their content might be in child elements)
        content_tags = {"article", "section", "main", "div", "p", "span", "li", "td", "th", "body", "html"}
        
        # Only remove clearly empty non-content tags
        changed = True
        max_iterations = 3  # Limit iterations to prevent over-removal
        iteration = 0
        
        while changed and iteration < max_iterations:
            changed = False
            iteration += 1
            for tag in soup.find_all():
                if tag.name in keep_empty or tag.name in content_tags:
                    continue
                # Only remove if truly empty (no text, no children with text)
                if not tag.get_text(strip=True) and not tag.find_all(keep_empty):
                    tag.decompose()
                    changed = True

    def get_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract the page title."""
        # Try og:title first
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return og_title["content"]

        # Try <title> tag
        title_tag = soup.find("title")
        if title_tag:
            return title_tag.get_text(strip=True)

        # Try <h1>
        h1_tag = soup.find("h1")
        if h1_tag:
            return h1_tag.get_text(strip=True)

        return None

    def get_body_html(self, soup: BeautifulSoup) -> str:
        """Get the HTML content of the body (or main/article if available)."""
        # Try to find main content container in order of preference
        # 1. <article> tag - most semantic for article content
        article = soup.find("article")
        if article and len(article.get_text(strip=True)) > 100:
            return str(article)
        
        # 2. <main> tag
        main = soup.find("main")
        if main and len(main.get_text(strip=True)) > 100:
            return str(main)
        
        # 3. Common content div classes
        for class_name in ["article-content", "post-content", "entry-content", "content", "article--viewer_content"]:
            content_div = soup.find("div", class_=lambda x: x and class_name in x)
            if content_div and len(content_div.get_text(strip=True)) > 100:
                return str(content_div)
        
        # 4. Fall back to body
        body = soup.find("body")
        if body:
            return str(body)

        return str(soup)
