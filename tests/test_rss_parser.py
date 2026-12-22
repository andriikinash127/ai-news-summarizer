import feedparser

from app.services.rss_parser import parse_entries
from unittest.mock import patch
from types import SimpleNamespace

from app.services.rss_parser import get_feed


def test_get_feed_returns_none_when_http_error():
    fake_feed = SimpleNamespace(status=500, entries=[], bozo=False)

    with patch("app.services.rss_parser.feedparser.parse", return_value=fake_feed):
        result = get_feed("https://example.com/rss")

    assert result is None


def test_get_feed_returns_none_when_feed_is_invalid():
    fake_feed = SimpleNamespace(status=200, entries=[], bozo=True)

    with patch("app.services.rss_parser.feedparser.parse", return_value=fake_feed):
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
