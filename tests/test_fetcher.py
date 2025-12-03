"""
Tests for the fetcher module.
"""

import pytest
from unittest.mock import Mock, patch
from src.fetcher import Fetcher


class TestFetcher:
    """Test cases for the Fetcher class."""

    def test_invalid_url(self):
        """Test that invalid URLs raise ValueError."""
        fetcher = Fetcher()
        with pytest.raises(ValueError, match="Invalid URL"):
            fetcher.fetch("not-a-url")

    def test_invalid_url_no_scheme(self):
        """Test that URLs without scheme raise ValueError."""
        fetcher = Fetcher()
        with pytest.raises(ValueError, match="Invalid URL"):
            fetcher.fetch("example.com")

    def test_empty_url(self):
        """Test that empty URLs raise ValueError."""
        fetcher = Fetcher()
        with pytest.raises(ValueError, match="Invalid URL"):
            fetcher.fetch("")

    @patch("src.fetcher.requests.Session")
    def test_successful_fetch(self, mock_session_class):
        """Test successful HTML fetch."""
        mock_response = Mock()
        mock_response.text = "<html><body>Test</body></html>"
        mock_response.headers = {"Content-Type": "text/html; charset=utf-8"}
        mock_response.apparent_encoding = "utf-8"
        mock_response.raise_for_status = Mock()

        mock_session = Mock()
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session

        fetcher = Fetcher()
        result = fetcher.fetch("https://example.com")

        assert result == "<html><body>Test</body></html>"
        mock_session.get.assert_called_once()

    @patch("src.fetcher.requests.Session")
    def test_non_html_content_type(self, mock_session_class):
        """Test that non-HTML content types raise ValueError."""
        mock_response = Mock()
        mock_response.headers = {"Content-Type": "application/json"}
        mock_response.raise_for_status = Mock()

        mock_session = Mock()
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session

        fetcher = Fetcher()
        with pytest.raises(ValueError, match="does not return HTML"):
            fetcher.fetch("https://example.com/api")

    def test_custom_headers(self):
        """Test that custom headers are applied."""
        custom_headers = {"Authorization": "Bearer token"}
        fetcher = Fetcher(headers=custom_headers)

        assert "Authorization" in fetcher.headers
        assert fetcher.headers["Authorization"] == "Bearer token"
        # Default headers should still be present
        assert "User-Agent" in fetcher.headers

    def test_context_manager(self):
        """Test fetcher as context manager."""
        with Fetcher() as fetcher:
            assert fetcher is not None
        # Session should be closed after exiting context

    def test_timeout_setting(self):
        """Test that timeout is properly set."""
        fetcher = Fetcher(timeout=60)
        assert fetcher.timeout == 60

    def test_ssl_verification_setting(self):
        """Test SSL verification setting."""
        fetcher = Fetcher(verify_ssl=False)
        assert fetcher.verify_ssl is False


class TestFetcherIntegration:
    """Integration tests for fetcher (marked to skip by default)."""

    @pytest.mark.skip(reason="Integration test - requires network")
    def test_fetch_real_page(self):
        """Test fetching a real web page."""
        with Fetcher() as fetcher:
            html = fetcher.fetch("https://example.com")
            assert "Example Domain" in html
