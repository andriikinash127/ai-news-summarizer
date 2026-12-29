import feedparser
import requests

from types import SimpleNamespace
from unittest.mock import patch

from app.services.rss_parser import get_feed, parse_entries


def test_get_feed_returns_feed_when_request_is_successful():
    rss_data = """
    <rss version="2.0">
        <channel>
            <title>Test</title>
            <item>
                <title>Test news</title>
                <link>https://example.com/news</link>
            </item>
        </channel>
    </rss>
    """

    fake_response = SimpleNamespace(content=rss_data.encode())
    fake_response.raise_for_status = lambda: None

    with patch(
        "app.services.rss_parser.requests.get",
        return_value=fake_response,
    ) as mock_get:
        result = get_feed("https://example.com/rss")

    mock_get.assert_called_once_with(
        "https://example.com/rss",
        timeout=(5, 15),
    )
    assert result is not None
    assert len(result.entries) == 1


def test_get_feed_returns_none_when_http_error():
    with patch(
        "app.services.rss_parser.requests.get",
        side_effect=requests.HTTPError("HTTP error"),
    ):
        result = get_feed("https://example.com/rss")

    assert result is None


def test_get_feed_returns_none_when_request_times_out():
    with patch(
        "app.services.rss_parser.requests.get",
        side_effect=requests.Timeout("Request timed out"),
    ):
        result = get_feed("https://example.com/rss")

    assert result is None


def test_get_feed_returns_none_when_feed_is_invalid():
    fake_response = SimpleNamespace(content=b"<invalid xml")
    fake_response.raise_for_status = lambda: None

    with patch(
        "app.services.rss_parser.requests.get",
        return_value=fake_response,
    ):
        result = get_feed("https://example.com/rss")

    assert result is None


def test_parse_entries_returns_news():
    rss_data = """
    <rss version="2.0">
        <channel>
            <title>Test</title>
            <item>
                <title>Test news</title>
                <link>https://example.com/news</link>
                <description>News description</description>
            </item>
        </channel>
    </rss>
    """

    feed = feedparser.parse(rss_data)

    result = parse_entries(feed, "Test source")

    assert len(result) == 1
    assert result[0]["source"] == "Test source"
    assert result[0]["title"] == "Test news"
    assert result[0]["url"] == "https://example.com/news"
    assert result[0]["summary"] == "News description"


def test_parse_entries_skips_news_without_title_or_url():
    rss_data = """
    <rss version="2.0">
        <channel>
            <title>Test</title>
            <item>
                <link>https://example.com/news</link>
            </item>
            <item>
                <title>News without URL</title>
            </item>
            <item>
                <title>Correct news</title>
                <link>https://example.com/correct</link>
            </item>
        </channel>
    </rss>
    """

    feed = feedparser.parse(rss_data)

    result = parse_entries(feed, "Test source")

    assert len(result) == 1
    assert result[0]["title"] == "Correct news"


def test_parse_entries_returns_empty_list_when_feed_is_none():
    result = parse_entries(None, "Test source")

    assert result == []
