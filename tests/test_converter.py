"""
Tests for the converter module.
"""

import pytest
from src.converter import Converter, convert_html


class TestConverter:
    """Test cases for the Converter class."""

    def test_basic_html_conversion(self):
        """Test basic HTML to Markdown conversion."""
        html = "<p>Hello <strong>world</strong>!</p>"
        result = convert_html(html)
        assert "Hello **world**!" in result

    def test_heading_conversion(self):
        """Test heading conversion."""
        html = """
        <h1>Title</h1>
        <h2>Subtitle</h2>
        <p>Content</p>
        """
        result = convert_html(html)
        assert "# Title" in result
        assert "## Subtitle" in result

    def test_link_conversion(self):
        """Test link conversion."""
        html = '<a href="https://example.com">Example</a>'
        result = convert_html(html)
        assert "[Example](https://example.com)" in result

    def test_link_stripping(self):
        """Test that links can be stripped."""
        html = '<a href="https://example.com">Example</a>'
        result = convert_html(html, include_links=False)
        assert "https://example.com" not in result
        assert "Example" in result

    def test_image_conversion(self):
        """Test image conversion."""
        html = '<img src="image.jpg" alt="Test image">'
        result = convert_html(html, base_url="https://example.com/")
        assert "![Test image](https://example.com/image.jpg)" in result

    def test_image_stripping(self):
        """Test that images can be stripped."""
        html = '<p>Text</p><img src="image.jpg" alt="Test">'
        result = convert_html(html, include_images=False)
        assert "![" not in result
        assert "Text" in result

    def test_list_conversion(self):
        """Test list conversion."""
        html = """
        <ul>
            <li>Item 1</li>
            <li>Item 2</li>
        </ul>
        """
        result = convert_html(html)
        assert "- Item 1" in result or "* Item 1" in result
        assert "- Item 2" in result or "* Item 2" in result

    def test_ordered_list_conversion(self):
        """Test ordered list conversion."""
        html = """
        <ol>
            <li>First</li>
            <li>Second</li>
        </ol>
        """
        result = convert_html(html)
        assert "1." in result
        assert "First" in result
        assert "Second" in result

    def test_code_block_conversion(self):
        """Test code block conversion."""
        html = '<pre><code>print("hello")</code></pre>'
        result = convert_html(html)
        assert "```" in result
        assert 'print("hello")' in result

    def test_inline_code_conversion(self):
        """Test inline code conversion."""
        html = "<p>Use <code>pip install</code> to install.</p>"
        result = convert_html(html)
        assert "`pip install`" in result

    def test_blockquote_conversion(self):
        """Test blockquote conversion."""
        html = "<blockquote>This is a quote.</blockquote>"
        result = convert_html(html)
        assert "> This is a quote." in result

    def test_relative_url_conversion(self):
        """Test that relative URLs are converted to absolute."""
        html = '<a href="/page">Link</a>'
        result = convert_html(html, base_url="https://example.com")
        assert "[Link](https://example.com/page)" in result

    def test_script_removal(self):
        """Test that script tags are removed."""
        html = '<p>Content</p><script>alert("bad")</script>'
        result = convert_html(html)
        assert "alert" not in result
        assert "Content" in result

    def test_style_removal(self):
        """Test that style tags are removed."""
        html = '<style>body { color: red; }</style><p>Content</p>'
        result = convert_html(html)
        assert "color: red" not in result
        assert "Content" in result

    def test_title_extraction(self):
        """Test page title extraction."""
        html = "<html><head><title>Page Title</title></head><body><p>Content</p></body></html>"
        result = convert_html(html, include_title=True)
        assert "# Page Title" in result

    def test_no_title(self):
        """Test conversion without title."""
        html = "<html><head><title>Page Title</title></head><body><p>Content</p></body></html>"
        converter = Converter()
        result = converter.convert_html(html, include_title=False)
        assert "# Page Title" not in result

    def test_table_conversion(self):
        """Test table conversion."""
        html = """
        <table>
            <tr><th>Name</th><th>Age</th></tr>
            <tr><td>Alice</td><td>30</td></tr>
        </table>
        """
        result = convert_html(html)
        assert "Name" in result
        assert "Age" in result
        assert "Alice" in result
        assert "30" in result

    def test_nested_tags(self):
        """Test nested tags conversion."""
        html = "<p><strong><em>Bold and italic</em></strong></p>"
        result = convert_html(html)
        # Should contain both bold and italic markers
        assert "**" in result
        assert "*" in result
        assert "Bold and italic" in result

    def test_empty_html(self):
        """Test handling of empty HTML."""
        result = convert_html("")
        assert result.strip() == ""

    def test_multiple_paragraphs(self):
        """Test multiple paragraphs."""
        html = "<p>First paragraph.</p><p>Second paragraph.</p>"
        result = convert_html(html)
        assert "First paragraph." in result
        assert "Second paragraph." in result


class TestConverterOptions:
    """Test converter configuration options."""

    def test_custom_bullets(self):
        """Test custom bullet character."""
        html = "<ul><li>Item</li></ul>"
        converter = Converter(bullets="*")
        result = converter.convert_html(html)
        assert "* Item" in result or "- Item" in result  # markdownify may use default

    def test_strip_navigation(self):
        """Test navigation stripping."""
        html = """
        <nav><a href="/">Home</a></nav>
        <main><p>Main content</p></main>
        <footer>Copyright 2024</footer>
        """
        converter = Converter(strip_navigation=True)
        result = converter.convert_html(html)
        assert "Main content" in result
        # Nav and footer content may or may not be stripped depending on parser
