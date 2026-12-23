from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from app.services.news_processor import (
    collect_rss_news,
    filter_today_news,
)

KYIV_TIMEZONE = ZoneInfo("Europe/Kyiv")


def create_news(url, published_at):
    return {
        "title": "Test news",
        "url": url,
        "published_at": published_at,
    }


@patch("app.services.news_processor.datetime")
def test_filter_today_news_returns_today_news(mock_datetime):
    today = datetime(2026, 12, 23, tzinfo=KYIV_TIMEZONE)
    mock_datetime.now.return_value = today
    mock_datetime.fromisoformat.side_effect = datetime.fromisoformat

    news = create_news(
        "https://example.com/news",
        "2026-12-23T08:00:00+00:00",
    )

    result = filter_today_news([news])

    assert result == [news]


@patch("app.services.news_processor.datetime")
def test_filter_today_news_skips_old_news(mock_datetime):
    today = datetime(2026, 12, 23, tzinfo=KYIV_TIMEZONE)
    mock_datetime.now.return_value = today

    news = create_news(
        "https://example.com/news",
        "2026-12-22T08:00:00+00:00",
    )

    result = filter_today_news([news])

    assert result == []


def test_filter_today_news_skips_news_without_date():
    news = create_news("https://example.com/news", None)

    result = filter_today_news([news])

    assert result == []


def test_filter_today_news_skips_invalid_date():
    news = create_news(
        "https://example.com/news",
        "invalid-date",
    )

    result = filter_today_news([news])

    assert result == []


def test_filter_today_news_returns_empty_list():
    result = filter_today_news([])

    assert result == []


@patch("app.services.news_processor.parse_entries")
@patch("app.services.news_processor.get_feed")
def test_collect_rss_news_returns_all_news(mock_get_feed, mock_parse_entries):
    mock_get_feed.side_effect = ["bbc_feed", "suspilne_feed", "pravda_feed"]
    mock_parse_entries.side_effect = [
        [{"title": "BBC news"}],
        [{"title": "Suspilne news"}],
        [{"title": "Pravda news"}],
    ]

    result = collect_rss_news()

    assert len(result) == 3
    assert result[0]["title"] == "BBC news"
    assert result[1]["title"] == "Suspilne news"
    assert result[2]["title"] == "Pravda news"
    assert mock_get_feed.call_count == 3


@patch("app.services.news_processor.parse_entries")
@patch("app.services.news_processor.get_feed")
def test_collect_rss_news_continues_when_source_fails(
    mock_get_feed,
    mock_parse_entries,
):
    mock_get_feed.side_effect = ["bbc_feed", None, "pravda_feed"]
    mock_parse_entries.side_effect = [
        [{"title": "BBC news"}],
        [],
        [{"title": "Pravda news"}],
    ]

    result = collect_rss_news()

    assert len(result) == 2
    assert mock_get_feed.call_count == 3
