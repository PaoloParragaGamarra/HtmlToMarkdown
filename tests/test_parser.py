"""
Tests for the parser module.
"""

import pytest
from bs4 import BeautifulSoup
from src.parser import Parser


class TestParser:
    """Test cases for the Parser class."""

    def test_basic_parsing(self):
        """Test basic HTML parsing."""
        html = "<html><body><p>Hello world</p></body></html>"
        parser = Parser()
        soup = parser.parse(html)
        assert soup.find("p").get_text() == "Hello world"

    def test_script_removal(self):
        """Test that script tags are removed."""
        html = '<p>Content</p><script>alert("test")</script>'
        parser = Parser()
        soup = parser.parse(html)
        assert soup.find("script") is None
        assert soup.find("p") is not None

    def test_style_removal(self):
        """Test that style tags are removed."""
        html = "<style>.test {}</style><p>Content</p>"
        parser = Parser()
        soup = parser.parse(html)
        assert soup.find("style") is None

    def test_custom_strip_tags(self):
        """Test custom tag stripping."""
        html = "<p>Keep</p><div>Remove</div>"
        parser = Parser(strip_tags=["div"])
        soup = parser.parse(html)
        assert soup.find("div") is None
        assert soup.find("p") is not None

    def test_navigation_stripping(self):
        """Test navigation element stripping."""
        html = """
        <nav>Navigation</nav>
        <main>Main content</main>
        <footer>Footer</footer>
        """
        parser = Parser(strip_navigation=True)
        soup = parser.parse(html)
        assert soup.find("nav") is None
        assert soup.find("footer") is None

    def test_comment_removal(self):
        """Test HTML comment removal."""
        html = "<p>Content</p><!-- This is a comment -->"
        parser = Parser()
        soup = parser.parse(html)
        text = str(soup)
        assert "This is a comment" not in text

    def test_relative_url_fixing(self):
        """Test relative URL conversion to absolute."""
        html = '<a href="/page">Link</a><img src="image.jpg">'
        parser = Parser(base_url="https://example.com")
        soup = parser.parse(html)

        link = soup.find("a")
        assert link["href"] == "https://example.com/page"

        img = soup.find("img")
        assert img["src"] == "https://example.com/image.jpg"

    def test_absolute_url_unchanged(self):
        """Test that absolute URLs are not modified."""
        html = '<a href="https://other.com/page">Link</a>'
        parser = Parser(base_url="https://example.com")
        soup = parser.parse(html)

        link = soup.find("a")
        assert link["href"] == "https://other.com/page"

    def test_get_title_from_title_tag(self):
        """Test title extraction from title tag."""
        html = "<html><head><title>Page Title</title></head><body></body></html>"
        parser = Parser()
        soup = parser.parse(html)
        title = parser.get_title(soup)
        assert title == "Page Title"

    def test_get_title_from_og_title(self):
        """Test title extraction from og:title meta tag."""
        html = '''
        <html>
        <head>
            <meta property="og:title" content="OG Title">
            <title>Regular Title</title>
        </head>
        <body></body>
        </html>
        '''
        parser = Parser()
        soup = parser.parse(html)
        title = parser.get_title(soup)
        assert title == "OG Title"

    def test_get_title_from_h1(self):
        """Test title extraction from h1 tag when no title tag."""
        html = "<html><body><h1>Heading Title</h1></body></html>"
        parser = Parser()
        soup = parser.parse(html)
        title = parser.get_title(soup)
        assert title == "Heading Title"

    def test_get_body_html_from_main(self):
        """Test body HTML extraction from main tag."""
        html = """
        <html>
        <body>
            <header>Header</header>
            <main><p>Main content</p></main>
            <footer>Footer</footer>
        </body>
        </html>
        """
        parser = Parser()
        soup = parser.parse(html)
        body = parser.get_body_html(soup)
        assert "Main content" in body

    def test_get_body_html_from_article(self):
        """Test body HTML extraction from article tag."""
        html = """
        <html>
        <body>
            <article><p>Article content</p></article>
        </body>
        </html>
        """
        parser = Parser()
        soup = parser.parse(html)
        body = parser.get_body_html(soup)
        assert "Article content" in body

    def test_srcset_url_fixing(self):
        """Test srcset attribute URL fixing."""
        html = '<img srcset="small.jpg 480w, large.jpg 800w">'
        parser = Parser(base_url="https://example.com/images/")
        soup = parser.parse(html)

        img = soup.find("img")
        srcset = img["srcset"]
        assert "https://example.com/images/small.jpg" in srcset
        assert "https://example.com/images/large.jpg" in srcset


class TestParserEdgeCases:
    """Test edge cases for the parser."""

    def test_empty_html(self):
        """Test parsing empty HTML."""
        parser = Parser()
        soup = parser.parse("")
        assert soup is not None

    def test_malformed_html(self):
        """Test parsing malformed HTML."""
        html = "<p>Unclosed paragraph<div>Mixed content</p></div>"
        parser = Parser()
        soup = parser.parse(html)
        # Should not raise, BeautifulSoup handles malformed HTML
        assert soup is not None

    def test_special_characters(self):
        """Test handling of special characters."""
        html = "<p>Special chars: &amp; &lt; &gt; &quot;</p>"
        parser = Parser()
        soup = parser.parse(html)
        text = soup.get_text()
        assert "&" in text
        assert "<" in text
        assert ">" in text

    def test_unicode_content(self):
        """Test handling of unicode content."""
        html = "<p>Unicode: 你好世界 🌍 émojis</p>"
        parser = Parser()
        soup = parser.parse(html)
        text = soup.get_text()
        assert "你好世界" in text
        assert "🌍" in text
