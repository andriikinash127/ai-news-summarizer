from unittest.mock import patch

import pytest

from app import create_app
from app.extensions import db
from app.models import News, Publication
from app.services.news_publisher import publish_news


def cleanup_news(url):
    news = News.query.filter_by(url=url).first()

    if news:
        db.session.delete(news)
        db.session.commit()


@patch("app.services.news_publisher.send_telegram_message")
def test_publish_news_success(mock_send):
    app = create_app()
    url = "https://example.com/publisher-test-v2"

    mock_send.return_value = {"message_id": 123}

    with app.app_context():
        cleanup_news(url)

        news = News(
            source_id=1,
            original_title="Test news",
            translated_title="Тестова новина",
            url=url,
            original_text="Test article text.",
            ai_summary="Тестовий опис.",
            status="pending",
        )

        try:
            db.session.add(news)
            db.session.commit()

            publication = publish_news(news.id)

            assert publication is not None
            assert publication["status"] == "published"
            assert publication["news_id"] == news.id
            assert publication["telegram_message_id"] == 123

            mock_send.assert_called_once()
        finally:
            db.session.rollback()
            cleanup_news(url)


def test_publish_news_returns_none_when_news_not_found():
    app = create_app()

    with app.app_context():
        result = publish_news(999999)

        assert result is None


@patch("app.services.news_publisher.send_telegram_message")
def test_publish_news_does_not_publish_duplicate(mock_send):
    app = create_app()
    url = "https://example.com/already-published-v2"

    with app.app_context():
        cleanup_news(url)

        news = News(
            source_id=1,
            original_title="Already published",
            url=url,
            original_text="Test article text.",
            status="pending",
        )

        publication = Publication(
            news=news,
            telegram_message_id=456,
            status="published",
        )

        try:
            db.session.add(news)
            db.session.add(publication)
            db.session.commit()

            result = publish_news(news.id)

            assert result is not None
            assert result["status"] == "published"
            assert result["news_id"] == news.id
            assert result["telegram_message_id"] == 456

            mock_send.assert_not_called()
        finally:
            db.session.rollback()
            cleanup_news(url)


@patch("app.services.news_publisher.send_telegram_message")
def test_publish_news_sets_failed_status_when_telegram_fails(mock_send):
    app = create_app()
    url = "https://example.com/telegram-error"

    mock_send.return_value = None

    with app.app_context():
        cleanup_news(url)

        news = News(
            source_id=1,
            original_title="Telegram error test",
            url=url,
            original_text="Test article text.",
            status="pending",
        )

        try:
            db.session.add(news)
            db.session.commit()

            with pytest.raises(RuntimeError, match="Failed to publish news"):
                publish_news(news.id)

            publication = Publication.query.filter_by(
                news_id=news.id
            ).first()

            assert publication is not None
            assert publication.status == "failed"
            assert publication.telegram_message_id is None
            assert publication.published_at is None

            mock_send.assert_called_once()
        finally:
            db.session.rollback()
            cleanup_news(url)


@patch("app.services.news_publisher.db.session.commit")
@patch("app.services.news_publisher.send_telegram_message")
def test_publish_news_rolls_back_when_commit_fails(mock_send, mock_commit):
    app = create_app()
    url = "https://example.com/commit-error"

    mock_send.return_value = {"message_id": 789}
    mock_commit.side_effect = Exception("Database error")

    with app.app_context():
        cleanup_news(url)

        news = News(
            source_id=1,
            original_title="Commit error test",
            url=url,
            original_text="Test article text.",
            status="pending",
        )

        db.session.add(news)
        db.session.flush()

        result = publish_news(news.id)

        assert result is None
        assert Publication.query.filter_by(
            news_id=news.id
        ).first() is None

        mock_send.assert_called_once()
