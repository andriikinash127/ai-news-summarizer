from app import create_app
from app.services.news_storage import news_exists
from app.models import News

from app.extensions import db
from app.services.news_storage import save_news


def test_news_exists_returns_false_for_missing_url():
    app = create_app()

    with app.app_context():
        result = news_exists("https://example.com/missing-news")

    assert result is False


def test_news_exists_returns_true_for_existing_url():
    app = create_app()

    with app.app_context():
        news = News.query.filter_by(
            url="https://example.com/test-news"
        ).first()

        result = news_exists(news.url)

    assert result is True


def test_save_news_creates_news():
    app = create_app()

    news_data = {
        "source_id": 1,
        "title": "Storage test",
        "url": "https://example.com/storage-test",
        "original_text": "Test article text.",
    }

    with app.app_context():
        existing_news = News.query.filter_by(
            url=news_data["url"]
        ).first()

        if existing_news:
            db.session.delete(existing_news)
            db.session.commit()

        news = save_news(news_data)

        assert news is not None
        assert news.original_title == "Storage test"

        db.session.delete(news)
        db.session.commit()


def test_save_news_does_not_create_duplicate():
    app = create_app()

    news_data = {
        "source_id": 1,
        "title": "Duplicate test",
        "url": "https://example.com/duplicate-test",
        "original_text": "Test article text.",
    }

    with app.app_context():
        first_news = save_news(news_data)
        second_news = save_news(news_data)

        assert first_news is not None
        assert second_news is None

        db.session.delete(first_news)
        db.session.commit()


def test_save_news_returns_none_when_save_fails():
    app = create_app()

    news_data = {
        "source_id": 999999,
        "title": "Error test",
        "url": "https://example.com/error-test",
        "original_text": "Test article text.",
    }

    with app.app_context():
        news = save_news(news_data)

        assert news is None

        assert News.query.filter_by(
            url=news_data["url"]
        ).first() is None
