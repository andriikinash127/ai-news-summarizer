from types import SimpleNamespace

from app.services.telegram_formatter import format_news_message


def test_format_news_message():
    news = SimpleNamespace(
        translated_title="Новий прорив у технологіях",
        original_title="New technology breakthrough",
        category=SimpleNamespace(name="Technology"),
        ai_summary="Компанія представила нову технологію.",
        key_facts=[
            "Технологію розробили у 2026 році.",
            "Вона прискорює обробку даних.",
        ],
        url="https://example.com/news",
    )

    result = format_news_message(news)

    assert "Новий прорив у технологіях" in result
    assert "Technology" in result
    assert "Компанія представила нову технологію." in result
    assert "Технологію розробили у 2026 році." in result
    assert "Вона прискорює обробку даних." in result
    assert 'href="https://example.com/news"' in result


def test_format_news_message_without_optional_fields():
    news = SimpleNamespace(
        translated_title=None,
        original_title="Original news title",
        category=None,
        ai_summary=None,
        key_facts=None,
        url="https://example.com/news",
    )

    result = format_news_message(news)

    assert "Original news title" in result
    assert "Без категорії" in result
    assert "Читати оригінал" in result
    assert "Ключові факти:" not in result


def test_format_news_message_escapes_html():
    news = SimpleNamespace(
        translated_title="<Breaking News>",
        original_title="Original title",
        category=SimpleNamespace(name="Science & Technology"),
        ai_summary="Research <result> is important.",
        key_facts=["Fact <one> & Fact two"],
        url="https://example.com/news?a=1&b=2",
    )

    result = format_news_message(news)

    assert "&lt;Breaking News&gt;" in result
    assert "Science &amp; Technology" in result
    assert "Research &lt;result&gt; is important." in result
    assert "Fact &lt;one&gt; &amp; Fact two" in result
    assert "a=1&amp;b=2" in result
