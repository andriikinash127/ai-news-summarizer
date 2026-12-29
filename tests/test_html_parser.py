from unittest.mock import patch

from app.services.html_parser import get_article_text


def test_get_article_text_returns_article_text():
    html = """
    <html>
        <body>
            <article>
                <p>First paragraph.</p>
                <p>Second paragraph.</p>
            </article>
        </body>
    </html>
    """

    with patch(
        "app.services.html_parser.get_html",
        return_value=html,
    ):
        result = get_article_text("https://example.com/news")

    assert result == "First paragraph.\n\nSecond paragraph."


def test_get_article_text_removes_unnecessary_elements():
    html = """
    <html>
        <body>
            <article>
                <p>Article text.</p>
                <nav>Navigation text.</nav>
                <footer>Footer text.</footer>
                <aside>Advertisement.</aside>
            </article>
        </body>
    </html>
    """

    with patch(
        "app.services.html_parser.get_html",
        return_value=html,
    ):
        result = get_article_text("https://example.com/news")

    assert result == "Article text."


def test_get_article_text_returns_none_when_article_not_found():
    html = """
    <html>
        <body>
            <div>
                <p>Some page content.</p>
            </div>
        </body>
    </html>
    """

    with patch(
        "app.services.html_parser.get_html",
        return_value=html,
    ):
        result = get_article_text("https://example.com/news")

    assert result is None


def test_get_article_text_returns_none_when_html_not_loaded():
    with patch(
        "app.services.html_parser.get_html",
        return_value=None,
    ):
        result = get_article_text("https://example.com/news")

    assert result is None


def test_get_article_text_returns_none_when_article_is_empty():
    html = """
    <html>
        <body>
            <article>
                <script>Some script</script>
                <style>Some styles</style>
            </article>
        </body>
    </html>
    """

    with patch(
        "app.services.html_parser.get_html",
        return_value=html,
    ):
        result = get_article_text("https://example.com/news")

    assert result is None


def test_get_article_text_skips_unwanted_text():
    html = """
    <html>
        <body>
            <article>
                <p>Useful article text.</p>
                <p>Підписуйтесь на наш канал.</p>
                <p>With reporting from BBC.</p>
                <p>Copyright 2026.</p>
            </article>
        </body>
    </html>
    """

    with patch(
        "app.services.html_parser.get_html",
        return_value=html,
    ):
        result = get_article_text("https://example.com/news")

    assert result == "Useful article text."


def test_get_article_text_includes_list_items():
    html = """
    <html>
        <body>
            <article>
                <p>Article paragraph.</p>
                <ul>
                    <li>First fact.</li>
                    <li>Second fact.</li>
                </ul>
            </article>
        </body>
    </html>
    """

    with patch(
        "app.services.html_parser.get_html",
        return_value=html,
    ):
        result = get_article_text("https://example.com/news")

    assert result == (
        "Article paragraph.\n\n"
        "First fact.\n\n"
        "Second fact."
    )
