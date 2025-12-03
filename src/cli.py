"""
Command-line interface for HtmlToMarkdown.
"""

import sys
import click
from pathlib import Path

from .converter import Converter


@click.command()
@click.argument("url")
@click.option(
    "-o", "--output",
    type=click.Path(),
    help="Output file path. If not specified, prints to stdout."
)
@click.option(
    "--no-title",
    is_flag=True,
    help="Don't include page title in output."
)
@click.option(
    "--no-images",
    is_flag=True,
    help="Strip images from output."
)
@click.option(
    "--no-links",
    is_flag=True,
    help="Strip links from output (keep text only)."
)
@click.option(
    "--strip-nav",
    is_flag=True,
    default=True,
    help="Strip navigation elements (nav, header, footer, aside)."
)
@click.option(
    "--extract-main",
    is_flag=True,
    help="Use readability to extract main content only."
)
@click.option(
    "--timeout",
    type=int,
    default=30,
    help="Request timeout in seconds."
)
@click.option(
    "--bullets",
    type=click.Choice(["-", "*", "+"]),
    default="-",
    help="Bullet character for unordered lists."
)
@click.option(
    "--wrap",
    type=int,
    default=0,
    help="Wrap lines at specified width (0 = no wrap)."
)
@click.option(
    "--browser",
    is_flag=True,
    help="Use headless browser to render JavaScript content."
)
@click.option(
    "--wait",
    type=int,
    default=2000,
    help="Wait time (ms) for JS rendering when using --browser."
)
@click.version_option(version="0.1.0")
def main(
    url: str,
    output: str,
    no_title: bool,
    no_images: bool,
    no_links: bool,
    strip_nav: bool,
    extract_main: bool,
    timeout: int,
    bullets: str,
    wrap: int,
    browser: bool,
    wait: int,
):
    """
    Convert a web page to Markdown.

    URL is the web page address to convert.

    Examples:

        htmltomd https://example.com

        htmltomd https://example.com -o output.md

        htmltomd https://example.com --extract-main --no-images
        
        htmltomd https://example.com --browser -o output.md
    """
    try:
        converter = Converter(
            strip_navigation=strip_nav,
            extract_main_content=extract_main,
            include_images=not no_images,
            include_links=not no_links,
            bullets=bullets,
            wrap_width=wrap,
        )

        markdown = converter.convert_url(
            url,
            include_title=not no_title,
            timeout=timeout,
            use_browser=browser,
            wait_time=wait,
        )

        if output:
            output_path = Path(output)
            output_path.write_text(markdown, encoding="utf-8")
            click.echo(f"Saved to {output_path}", err=True)
        else:
            click.echo(markdown)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
