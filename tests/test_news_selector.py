
from unittest.mock import patch

from app.services.news_selector import select_unique_news


NEWS_LIST = [
    {
        "title": "OpenAI представила нову модель",
        "original_text": "OpenAI представила нову AI-модель.",
        "url": "https://example.com/news-1",
    },
    {
        "title": "Компанія запустила нову технологію",
        "original_text": "Компанія оголосила про запуск технології.",
        "url": "https://example.com/news-2",
    },
]


@patch("app.services.news_selector.are_news_duplicates")
def test_select_unique_news_returns_all_unique_news(mock_compare):
    mock_compare.return_value = False

    result = select_unique_news(NEWS_LIST)

    assert result == NEWS_LIST
    assert mock_compare.call_count == 1


@patch("app.services.news_selector.are_news_duplicates")
def test_select_unique_news_skips_duplicates(mock_compare):
    mock_compare.return_value = True

    result = select_unique_news(NEWS_LIST)

    assert result == [NEWS_LIST[0]]


@patch("app.services.news_selector.are_news_duplicates")
def test_select_unique_news_skips_news_when_comparison_fails(
    mock_compare,
):
    mock_compare.return_value = None

    result = select_unique_news(NEWS_LIST)

    assert result == [NEWS_LIST[0]]


def test_select_unique_news_returns_empty_list():
    result = select_unique_news([])

    assert result == []
