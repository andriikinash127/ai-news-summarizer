from unittest.mock import patch

from app.services.news_selector import select_unique_news


NEWS_LIST = [
    {
        "title": "OpenAI представила нову модель",
        "original_text": "OpenAI представила нову AI-модель.",
        "url": "https://example.com/news-1",
        "analysis": {
            "translated_title": "OpenAI introduced a new model",
            "summary": "OpenAI представила нову модель штучного інтелекту.",
            "key_facts": [
                "Компанія OpenAI представила нову модель.",
                "Модель використовує штучний інтелект.",
            ],
            "category": "Technology",
        },
    },
    {
        "title": "Компанія запустила нову технологію",
        "original_text": "Компанія оголосила про запуск технології.",
        "url": "https://example.com/news-2",
        "analysis": {
            "translated_title": "Company launched a new technology",
            "summary": "Компанія оголосила про запуск нової технології.",
            "key_facts": [
                "Компанія запустила нову технологію.",
                "Технологія має нові можливості.",
            ],
            "category": "Technology",
        },
    },
]


POTENTIAL_DUPLICATES = [
    {
        "title": "OpenAI представила нову модель GPT",
        "original_text": "OpenAI представила нову модель штучного інтелекту.",
        "url": "https://example.com/news-3",
        "analysis": {
            "translated_title": "OpenAI introduced a new GPT model",
            "summary": "OpenAI представила нову модель штучного інтелекту.",
            "key_facts": [
                "OpenAI представила нову модель.",
                "Нова модель використовує штучний інтелект.",
            ],
            "category": "Technology",
        },
    },
    {
        "title": "OpenAI оголосила про запуск нової AI-моделі",
        "original_text": "Компанія OpenAI повідомила про випуск нової моделі AI.",
        "url": "https://example.com/news-4",
        "analysis": {
            "translated_title": "OpenAI announced a new AI model",
            "summary": "OpenAI повідомила про випуск нової моделі штучного інтелекту.",
            "key_facts": [
                "OpenAI випустила нову модель.",
                "Модель використовує штучний інтелект.",
            ],
            "category": "Technology",
        },
    },
]


def test_select_unique_news_returns_all_different_news():
    with patch(
        "app.services.news_selector.are_news_duplicates"
    ) as mock_compare:
        result = select_unique_news(NEWS_LIST)

    assert result == NEWS_LIST
    mock_compare.assert_not_called()


@patch("app.services.news_selector.are_news_duplicates")
def test_select_unique_news_keeps_similar_news_when_not_duplicates(
    mock_compare,
):
    mock_compare.return_value = False

    result = select_unique_news(POTENTIAL_DUPLICATES)

    assert result == POTENTIAL_DUPLICATES
    mock_compare.assert_called_once()


@patch("app.services.news_selector.are_news_duplicates")
def test_select_unique_news_skips_confirmed_duplicates(mock_compare):
    mock_compare.return_value = True

    result = select_unique_news(POTENTIAL_DUPLICATES)

    assert result == [POTENTIAL_DUPLICATES[0]]
    mock_compare.assert_called_once()


@patch("app.services.news_selector.are_news_duplicates")
def test_select_unique_news_keeps_news_when_comparison_fails(
    mock_compare,
):
    mock_compare.return_value = None

    result = select_unique_news(POTENTIAL_DUPLICATES)

    assert result == POTENTIAL_DUPLICATES
    mock_compare.assert_called_once()


def test_select_unique_news_returns_empty_list():
    result = select_unique_news([])

    assert result == []


def test_select_unique_news_detects_similar_event_with_different_wording():
    first_news = {
        "title": "Росія атакувала Київ дронами",
        "url": "https://example.com/news-5",
        "analysis": {
            "translated_title": "Russia attacked Kyiv with drones",
            "summary": "Внаслідок атаки безпілотників у Києві пошкоджено будівлі.",
            "key_facts": [
                "У Києві сталася атака безпілотників.",
                "Пошкоджено цивільну інфраструктуру.",
            ],
            "category": "Ukraine",
        },
    }

    second_news = {
        "title": "У столиці зафіксували наслідки нічної атаки БпЛА",
        "url": "https://example.com/news-6",
        "analysis": {
            "translated_title": "Consequences of overnight drone attack in Kyiv",
            "summary": (
                "У Києві після нічної атаки безпілотників виявили пошкодження будівель."
            ),
            "key_facts": [
                "Нічна атака безпілотників сталася у Києві.",
                "Пошкоджено цивільну інфраструктуру.",
            ],
            "category": "Ukraine",
        },
    }

    with patch(
        "app.services.news_selector.are_news_duplicates"
    ) as mock_compare:
        mock_compare.return_value = True

        result = select_unique_news([first_news, second_news])

    assert result == [first_news]
    mock_compare.assert_called_once()
