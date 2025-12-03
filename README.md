# HtmlToMarkdown

A Python library and CLI tool to convert web pages to Markdown format.

## Features

- 🌐 Fetch web pages and convert them to clean Markdown
- 🧹 Automatic removal of scripts, styles, and other non-content elements
- 📝 Optionally extract only the main content using readability
- 🔗 Convert relative URLs to absolute
- 🖼️ Preserve images and links (or optionally strip them)
- 💻 Both library API and command-line interface
- 🌐 **Browser mode** - Render JavaScript-heavy pages with Playwright

---

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [CLI Usage](#cli-usage)
- [API Reference](#api-reference)
- [Project Architecture](#project-architecture)
- [Code Structure](#code-structure)
- [Development](#development)
- [Dependencies](#dependencies)
- [License](#license)

---

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/HtmlToMarkdown.git
cd HtmlToMarkdown

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
pip install -e .

# (Optional) For browser-based rendering of JS pages
pip install playwright
playwright install chromium
```

---

## Quick Start

### As a Library

```python
from src import convert_url, convert_html

# Convert a URL to Markdown
markdown = convert_url("https://example.com/article")
print(markdown)

# Convert HTML string to Markdown
html = "<h1>Hello</h1><p>World</p>"
markdown = convert_html(html)
print(markdown)
```

### With More Control

```python
from src import Converter

converter = Converter(
    strip_navigation=True,      # Remove header, footer, aside
    extract_main_content=True,  # Use readability to get main content
    include_images=True,        # Include images in output
    include_links=True,         # Include links in output
)

markdown = converter.convert_url("https://example.com")
print(markdown)
```

### For JavaScript-Rendered Pages

```python
from src import convert_url

# Use headless browser to render JavaScript before converting
markdown = convert_url(
    "https://example.com/spa-page",
    use_browser=True,
    wait_time=3000  # Wait 3 seconds for JS to render
)
print(markdown)
```

### Command Line

```bash
# Basic usage - print to stdout
htmltomd https://example.com

# Save to file
htmltomd https://example.com -o article.md

# Extract main content only
htmltomd https://example.com --extract-main -o article.md

# Use browser for JS-rendered content
htmltomd https://example.com --browser -o article.md

# See all options
htmltomd --help
```

---

## CLI Usage

### CLI Options

| Option | Description |
|--------|-------------|
| `-o, --output FILE` | Save output to file instead of stdout |
| `--no-title` | Don't include page title as H1 |
| `--no-images` | Strip images from output |
| `--no-links` | Strip links (keep text only) |
| `--strip-nav` | Strip navigation elements (default: true) |
| `--extract-main` | Use readability to extract main content |
| `--timeout SECONDS` | Request timeout (default: 30) |
| `--bullets CHAR` | Bullet character: `-`, `*`, or `+` |
| `--wrap WIDTH` | Wrap lines at width (0 = no wrap) |
| `--browser` | Use headless browser to render JavaScript |
| `--wait MS` | Wait time (ms) for JS rendering (default: 2000) |

---

## API Reference

### `convert_url(url, **kwargs)`

Convert a URL to Markdown.

```python
markdown = convert_url(
    "https://example.com",
    strip_navigation=True,
    include_images=False,
    use_browser=False,      # Set True for JS-rendered pages
    wait_time=2000,         # Wait time for browser rendering
)
```

### `convert_html(html, base_url=None, **kwargs)`

Convert an HTML string to Markdown.

```python
markdown = convert_html(
    "<p>Hello <strong>world</strong></p>",
    base_url="https://example.com",  # For resolving relative URLs
)
```

### `Converter` Class

For full control, use the `Converter` class directly:

```python
from src import Converter

converter = Converter(
    strip_tags=["div.ad", "span.promo"],  # Additional tags to remove
    strip_navigation=True,
    extract_main_content=False,
    include_images=True,
    include_links=True,
    heading_style="atx",  # "atx" (#) or "setext" (underline)
    bullets="-",
    wrap_width=0,
)

# Convert URL
markdown = converter.convert_url(url, include_title=True, timeout=30)

# Convert HTML
markdown = converter.convert_html(html, base_url=None, include_title=True)
```

---

## Project Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                           CLI (cli.py)                           │
│         Command-line interface using Click framework             │
└───────────────────────────────┬──────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                      Converter (converter.py)                    │
│    Main orchestrator - coordinates fetching, parsing, and        │
│    markdown conversion                                           │
└───────────────────────────────┬──────────────────────────────────┘
                                │
          ┌─────────────────────┼─────────────────────┐
          ▼                     ▼                     ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ Fetcher          │  │ BrowserFetcher   │  │ Parser           │
│ (fetcher.py)     │  │(browser_fetcher) │  │ (parser.py)      │
│                  │  │                  │  │                  │
│ HTTP requests    │  │ Playwright-based │  │ HTML cleaning &  │
│ for static pages │  │ for JS-rendered  │  │ content extract. │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

### Data Flow

1. **URL Input** → User provides a URL via CLI or API
2. **Fetching** → `Fetcher` (HTTP) or `BrowserFetcher` (Playwright) retrieves HTML
3. **Parsing** → `Parser` cleans HTML (removes scripts, styles, navigation)
4. **Extraction** → Optionally uses `readability-lxml` to extract main content
5. **Conversion** → `markdownify` converts clean HTML to Markdown
6. **Output** → Clean Markdown returned to user

---

## Code Structure

```
HtmlToMarkdown/
├── src/                    # Main source code
│   ├── __init__.py         # Package exports (Converter, convert_url, convert_html)
│   ├── cli.py              # Command-line interface (Click)
│   ├── converter.py        # Main Converter class & convenience functions
│   ├── fetcher.py          # HTTP-based page fetching (requests)
│   ├── browser_fetcher.py  # Browser-based fetching (Playwright)
│   └── parser.py           # HTML parsing & cleaning (BeautifulSoup)
├── tests/                  # Unit tests
│   ├── test_converter.py   # Tests for converter module
│   ├── test_fetcher.py     # Tests for fetcher module
│   └── test_parser.py      # Tests for parser module
├── pyproject.toml          # Project configuration & dependencies
├── requirements.txt        # Pip dependencies
├── setup.py                # Legacy setup file
└── README.md               # This file
```

### Module Descriptions

#### `src/__init__.py`
Package entry point. Exports the main public API:
- `Converter` - Main class for conversion
- `convert_url()` - Quick function to convert a URL
- `convert_html()` - Quick function to convert HTML string

#### `src/cli.py`
Command-line interface built with **Click**. Handles:
- Argument parsing (`URL`, `-o`, `--extract-main`, etc.)
- Browser mode flag (`--browser`, `--wait`)
- Output to file or stdout

#### `src/converter.py`
**Core module** - The main `Converter` class that orchestrates the conversion pipeline:

| Method | Description |
|--------|-------------|
| `__init__()` | Configure conversion options (strip_navigation, include_images, etc.) |
| `convert_url()` | Fetch URL and convert to Markdown |
| `convert_html()` | Convert HTML string to Markdown |
| `_to_markdown()` | Internal: uses `markdownify` for HTML→Markdown |
| `_cleanup_markdown()` | Internal: removes extra blank lines, trailing whitespace |

Also includes:
- `CustomMarkdownConverter` - Extended markdownify converter with better code block handling
- `convert_url()` / `convert_html()` - Convenience functions

#### `src/fetcher.py`
HTTP-based fetching using **requests**:

| Feature | Description |
|---------|-------------|
| Custom User-Agent | Mimics Chrome browser |
| Encoding handling | UTF-8 with fallback to detected encoding |
| SSL verification | Configurable |
| Timeout | Configurable (default 30s) |
| Context manager | Use with `with Fetcher() as f:` |

#### `src/browser_fetcher.py`
Headless browser fetching using **Playwright** (optional):

| Method | Description |
|--------|-------------|
| `fetch()` | Load page, wait for network idle, return rendered HTML |
| `fetch_with_scroll()` | Scroll page to trigger lazy-loaded content |

**Use when:** Target page relies heavily on JavaScript for content rendering.

#### `src/parser.py`
HTML parsing and cleaning using **BeautifulSoup** + **lxml**:

| Feature | Description |
|---------|-------------|
| Tag removal | Removes `<script>`, `<style>`, `<form>`, etc. |
| Navigation stripping | Optionally removes `<header>`, `<footer>`, `<aside>` |
| Main content extraction | Uses `readability-lxml` for article extraction |
| URL normalization | Converts relative URLs to absolute |
| Code block normalization | Handles nested `<pre>` tags, syntax highlighting spans |
| Heading cleanup | Removes "Link to this heading" anchors |

---

## Development

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/HtmlToMarkdown.git
cd HtmlToMarkdown

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
pip install -e ".[dev]"
```

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_converter.py
```

### Test Structure

| Test File | Covers |
|-----------|--------|
| `test_converter.py` | HTML→Markdown conversion, options, edge cases |
| `test_fetcher.py` | HTTP fetching, encoding, error handling |
| `test_parser.py` | HTML cleaning, content extraction |

---

## Dependencies

| Package | Purpose |
|---------|---------|
| **requests** | HTTP requests for fetching web pages |
| **beautifulsoup4** | HTML parsing and manipulation |
| **lxml** | Fast HTML/XML parser (backend for BeautifulSoup) |
| **markdownify** | HTML to Markdown conversion |
| **readability-lxml** | Extract main article content (like Firefox Reader View) |
| **click** | CLI framework |
| **playwright** | *(Optional)* Headless browser for JS-rendered pages |

### Dev Dependencies

| Package | Purpose |
|---------|---------|
| **pytest** | Testing framework |
| **pytest-cov** | Test coverage reporting |

---

## License

MIT License - see LICENSE file for details.

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
