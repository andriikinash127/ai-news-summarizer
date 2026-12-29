from datetime import datetime
from unittest.mock import patch, MagicMock
from zoneinfo import ZoneInfo

from app.services.news_processor import (
    add_source_ids,
    analyze_news_list,
    collect_rss_news,
    process_news,
    save_processed_news,
    select_unique_important_news,
    fetch_article_text,
    filter_today_news,
    filter_existing_news,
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


@patch("app.services.news_processor.get_article_text")
def test_fetch_article_text_returns_news_with_text(mock_get_text):
    news_list = [
        {
            "title": "Test news",
            "url": "https://example.com/news",
        }
    ]
    mock_get_text.return_value = "Full article text"

    result = fetch_article_text(news_list)

    assert len(result) == 1
    assert result[0]["original_text"] == "Full article text"
    assert "original_text" not in news_list[0]


@patch("app.services.news_processor.get_article_text")
def test_fetch_article_text_skips_news_without_text(mock_get_text):
    news_list = [
        {
            "title": "Test news",
            "url": "https://example.com/news",
        }
    ]
    mock_get_text.return_value = None

    result = fetch_article_text(news_list)

    assert result == []


def test_fetch_article_text_returns_empty_list():
    assert fetch_article_text([]) == []


@patch("app.services.news_processor.News")
def test_filter_existing_news_skips_saved_news(mock_news):
    news_list = [
        {"url": "https://example.com/1"},
        {"url": "https://example.com/2"},
    ]
    query = mock_news.query.with_entities.return_value
    query.filter.return_value.all.return_value = [
        ("https://example.com/1",),
    ]

    result = filter_existing_news(news_list)

    assert result == [news_list[1]]
    query.filter.return_value.all.assert_called_once_with()


@patch("app.services.news_processor.News")
def test_filter_existing_news_returns_all_new_news(mock_news):
    news_list = [
        {"url": "https://example.com/1"},
        {"url": "https://example.com/2"},
    ]
    query = mock_news.query.with_entities.return_value
    query.filter.return_value.all.return_value = []

    result = filter_existing_news(news_list)

    assert result == news_list


@patch("app.services.news_processor.News")
def test_filter_existing_news_returns_empty_list(mock_news):
    assert filter_existing_news([]) == []
    mock_news.query.with_entities.assert_not_called()


@patch("app.services.news_processor.analyze_news")
def test_analyze_news_list(mock_analyze_news):
    news = {
        "title": "Test news",
        "url": "https://example.com/news",
        "original_text": "Test article text",
    }

    analysis = {
        "importance_score": 8,
        "is_important": True,
        "category": "Technology",
        "translated_title": "Тестова новина",
        "summary": "Короткий опис",
        "key_facts": ["Факт 1"],
    }

    mock_analyze_news.return_value = analysis

    result = analyze_news_list([news])

    assert len(result) == 1
    assert result[0]["analysis"] == analysis
    assert "analysis" not in news


@patch("app.services.news_processor.analyze_news")
def test_analyze_news_list_skips_failed_analysis(mock_analyze_news):
    news = {
        "title": "Test news",
        "url": "https://example.com/news",
        "original_text": "Test article text",
    }

    mock_analyze_news.return_value = None

    result = analyze_news_list([news])

    assert result == []


def test_analyze_news_list_empty():
    result = analyze_news_list([])

    assert result == []


@patch("app.services.news_processor.analyze_news")
def test_analyze_news_list_skips_unimportant_news(mock_analyze_news):
    news = {
        "title": "Test news",
        "url": "https://example.com/news",
        "original_text": "Test article text",
    }

    analysis = {
        "importance_score": 4,
        "is_important": False,
        "category": "Technology",
        "translated_title": "Тестова новина",
        "summary": "Короткий опис",
        "key_facts": ["Факт 1"],
    }

    mock_analyze_news.return_value = analysis

    result = analyze_news_list([news])

    assert result == []


@patch("app.services.news_processor.analyze_news")
def test_analyze_news_list_skips_invalid_analysis(mock_analyze_news):
    news = {
        "title": "Test news",
        "url": "https://example.com/news",
        "original_text": "Test article text",
    }

    invalid_analysis = {
        "importance_score": 8,
        "is_important": True,
        "category": "Unknown category",
        "translated_title": "Тестова новина",
        "summary": "Короткий опис",
        "key_facts": ["Факт 1"],
    }

    mock_analyze_news.return_value = invalid_analysis

    result = analyze_news_list([news])

    assert result == []


@patch("app.services.news_processor.select_unique_news")
def test_select_unique_important_news(mock_select_unique_news):
    news_list = [
        {"url": "https://example.com/1"},
        {"url": "https://example.com/2"},
    ]

    mock_select_unique_news.return_value = [news_list[0]]

    result = select_unique_important_news(news_list)

    mock_select_unique_news.assert_called_once_with(news_list)
    assert result == [news_list[0]]


def test_select_unique_important_news_empty():
    result = select_unique_important_news([])

    assert result == []


@patch("app.services.news_processor.NewsSource")
def test_add_source_ids(mock_news_source):
    news = {
        "source": "BBC",
        "title": "Test news",
        "url": "https://example.com/news",
    }

    mock_source = MagicMock()
    mock_source.name = "BBC"
    mock_source.id = 1

    mock_news_source.query.all.return_value = [mock_source]

    result = add_source_ids([news])

    assert len(result) == 1
    assert result[0]["source_id"] == 1
    assert result[0]["source"] == "BBC"


@patch("app.services.news_processor.NewsSource")
def test_add_source_ids_skips_unknown_source(mock_news_source):
    news = {
        "source": "Unknown source",
        "title": "Test news",
        "url": "https://example.com/news",
    }

    mock_news_source.query.all.return_value = []

    result = add_source_ids([news])

    assert result == []


def test_add_source_ids_empty():
    result = add_source_ids([])

    assert result == []


@patch("app.services.news_processor.save_news")
def test_save_processed_news(mock_save_news):
    news = {
        "url": "https://example.com/news",
        "analysis": {"is_important": True},
    }

    saved_news = object()
    mock_save_news.return_value = saved_news

    result = save_processed_news([news])

    mock_save_news.assert_called_once_with(
        news,
        news["analysis"],
    )
    assert result == [saved_news]


@patch("app.services.news_processor.save_news")
def test_save_processed_news_skips_failed_save(mock_save_news):
    news = {
        "url": "https://example.com/news",
        "analysis": {"is_important": True},
    }

    mock_save_news.return_value = None

    result = save_processed_news([news])

    assert result == []


def test_save_processed_news_empty():
    result = save_processed_news([])

    assert result == []


@patch("app.services.news_processor.save_processed_news")
@patch("app.services.news_processor.add_source_ids")
@patch("app.services.news_processor.select_unique_important_news")
@patch("app.services.news_processor.analyze_news_list")
@patch("app.services.news_processor.fetch_article_text")
@patch("app.services.news_processor.filter_existing_news")
@patch("app.services.news_processor.filter_today_news")
def test_process_news(
    mock_filter_today,
    mock_filter_existing,
    mock_fetch_text,
    mock_analyze,
    mock_select_unique,
    mock_add_source_ids,
    mock_save,
):
    news = [{"url": "https://example.com/news"}]
    saved_news = [object()]

    mock_filter_today.return_value = news
    mock_filter_existing.return_value = news
    mock_fetch_text.return_value = news
    mock_analyze.return_value = news
    mock_select_unique.return_value = news
    mock_add_source_ids.return_value = news
    mock_save.return_value = saved_news

    result = process_news(news)

    mock_filter_today.assert_called_once_with(news)
    mock_filter_existing.assert_called_once_with(news)
    mock_fetch_text.assert_called_once_with(news)
    mock_analyze.assert_called_once_with(news)
    mock_select_unique.assert_called_once_with(news)
    mock_add_source_ids.assert_called_once_with(news)
    mock_save.assert_called_once_with(news)

    assert result == saved_news
