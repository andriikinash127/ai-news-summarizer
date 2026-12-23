import pytest

from app.services.gemini_service import validate_analysis

from unittest.mock import Mock, patch

from app.services.gemini_service import analyze_news


def test_validate_analysis_returns_true_for_valid_data():
    data = {
        "importance_score": 8,
        "is_important": True,
        "category": "Technology",
        "translated_title": "Нова модель штучного інтелекту",
        "summary": "Компанія представила нову модель.",
        "key_facts": [
            "Компанія представила нову модель",
            "Модель покращує можливості міркування",
        ],
    }

    assert validate_analysis(data) is True


@pytest.mark.parametrize(
    "field, value",
    [
        ("importance_score", 11),
        ("importance_score", "8"),
        ("is_important", "true"),
        ("is_important", False),
        ("category", "Unknown"),
        ("translated_title", ""),
        ("summary", ""),
        ("key_facts", []),
        ("key_facts", ["", "Valid fact"]),
    ],
)
def test_validate_analysis_returns_false_for_invalid_data(field, value):
    data = {
        "importance_score": 8,
        "is_important": True,
        "category": "Technology",
        "translated_title": "Нова модель штучного інтелекту",
        "summary": "Компанія представила нову модель.",
        "key_facts": ["Компанія представила нову модель"],
    }

    data[field] = value

    assert validate_analysis(data) is False


@patch("app.services.gemini_service.get_gemini_client")
def test_analyze_news_returns_none_for_invalid_json(mock_get_client):
    mock_client = Mock()
    mock_client.models.generate_content.return_value.text = "invalid json"
    mock_get_client.return_value = mock_client

    result = analyze_news("Test title", "Test article")

    assert result is None


@patch("app.services.gemini_service.get_gemini_client")
def test_analyze_news_returns_none_when_api_fails(mock_get_client):
    mock_client = Mock()
    mock_client.models.generate_content.side_effect = Exception(
        "API error"
    )
    mock_get_client.return_value = mock_client

    result = analyze_news("Test title", "Test article")

    assert result is None
