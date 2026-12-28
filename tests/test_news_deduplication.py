
from unittest.mock import MagicMock, patch

import pytest

from app.services.news_deduplication import are_news_duplicates


FIRST_NEWS = {
    "title": "OpenAI представила нову модель",
    "original_text": "Компанія OpenAI представила нову AI-модель.",
    "analysis": {
        "translated_title": "OpenAI introduces a new model",
        "summary": "OpenAI представила нову модель штучного інтелекту.",
        "key_facts": [
            "Компанія OpenAI представила нову AI-модель.",
            "Модель призначена для роботи зі штучним інтелектом.",
        ],
    },
}

SECOND_NEWS = {
    "title": "OpenAI випустила нову AI-модель",
    "original_text": "OpenAI оголосила про запуск нової моделі.",
    "analysis": {
        "translated_title": "OpenAI releases a new AI model",
        "summary": "OpenAI оголосила про запуск нової моделі штучного інтелекту.",
        "key_facts": [
            "OpenAI оголосила про запуск нової моделі.",
            "Нова модель призначена для роботи зі штучним інтелектом.",
        ],
    },
}


@pytest.fixture(autouse=True)
def mock_gemini_rate_limiter():
    with patch(
        "app.services.news_deduplication.wait_for_gemini_request"
    ):
        yield


@patch("app.services.news_deduplication.get_gemini_client")
def test_are_news_duplicates_returns_true(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_response = MagicMock()
    mock_response.text = '{"is_duplicate": true}'

    mock_client.models.generate_content.return_value = mock_response

    result = are_news_duplicates(FIRST_NEWS, SECOND_NEWS)

    assert result is True
    mock_client.models.generate_content.assert_called_once()


@patch("app.services.news_deduplication.get_gemini_client")
def test_are_news_duplicates_returns_false(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_response = MagicMock()
    mock_response.text = '{"is_duplicate": false}'

    mock_client.models.generate_content.return_value = mock_response

    result = are_news_duplicates(FIRST_NEWS, SECOND_NEWS)

    assert result is False


@patch("app.services.news_deduplication.get_gemini_client")
def test_are_news_duplicates_returns_false_for_invalid_json(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_response = MagicMock()
    mock_response.text = "This is not JSON"

    mock_client.models.generate_content.return_value = mock_response

    result = are_news_duplicates(FIRST_NEWS, SECOND_NEWS)

    assert result is None


@patch("app.services.news_deduplication.get_gemini_client")
def test_are_news_duplicates_returns_false_for_invalid_response(
    mock_get_client,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_response = MagicMock()
    mock_response.text = '{"is_duplicate": "yes"}'

    mock_client.models.generate_content.return_value = mock_response

    result = are_news_duplicates(FIRST_NEWS, SECOND_NEWS)

    assert result is None


@patch("app.services.news_deduplication.get_gemini_client")
def test_are_news_duplicates_returns_false_when_api_fails(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.side_effect = Exception("API error")

    result = are_news_duplicates(FIRST_NEWS, SECOND_NEWS)

    assert result is None
