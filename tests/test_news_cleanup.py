from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app import create_app
from app.extensions import db
from app.models import News, Publication
from app.services.news_cleanup import delete_old_news


def test_delete_old_news_removes_news_older_than_7_days():
    app = create_app()

    with app.app_context():
        old_news_count = News.query.filter(
            News.published_at
            < datetime.now(ZoneInfo("Europe/Kyiv")) - timedelta(days=7)
        ).count()

        news = News(
            source_id=1,
            original_title="Old test news",
            url="https://example.com/old-test-news",
            original_text="Old article text.",
            published_at=(
                datetime.now(ZoneInfo("Europe/Kyiv")) - timedelta(days=8)
            ),
            status="pending",
        )

        db.session.add(news)
        db.session.commit()

        news_id = news.id

        deleted_count = delete_old_news()

        assert deleted_count == old_news_count + 1
        assert db.session.get(News, news_id) is None


def test_delete_old_news_keeps_recent_news():
    app = create_app()

    with app.app_context():
        news = News(
            source_id=1,
            original_title="Recent test news",
            url="https://example.com/recent-test-news",
            original_text="Recent article text.",
            published_at=(
                datetime.now(ZoneInfo("Europe/Kyiv")) - timedelta(days=2)
            ),
            status="pending",
        )

        db.session.add(news)
        db.session.commit()

        news_id = news.id

        deleted_count = delete_old_news()

        assert deleted_count == 0
        assert db.session.get(News, news_id) is not None

        db.session.delete(news)
        db.session.commit()


def test_delete_old_news_returns_zero_when_no_old_news():
    app = create_app()

    with app.app_context():
        deleted_count = delete_old_news()

        assert deleted_count == 0


def test_delete_old_news_also_deletes_publication():
    app = create_app()

    with app.app_context():
        news = News(
            source_id=1,
            original_title="Old news with publication",
            url="https://example.com/old-news-publication",
            original_text="Old article text.",
            published_at=(
                datetime.now(ZoneInfo("Europe/Kyiv")) - timedelta(days=8)
            ),
            status="pending",
        )

        db.session.add(news)
        db.session.commit()

        publication = Publication(
            news_id=news.id,
            status="published",
        )

        db.session.add(publication)
        db.session.commit()

        publication_id = publication.id

        deleted_count = delete_old_news()

        assert deleted_count == 1
        assert db.session.get(Publication, publication_id) is None


def test_delete_old_news_rolls_back_when_commit_fails(monkeypatch):
    app = create_app()

    with app.app_context():
        news = News(
            source_id=1,
            original_title="Old news for rollback",
            url="https://example.com/old-news-rollback",
            original_text="Old article text.",
            published_at=(
                datetime.now(ZoneInfo("Europe/Kyiv")) - timedelta(days=8)
            ),
            status="pending",
        )

        db.session.add(news)
        db.session.commit()

        news_id = news.id

        def raise_error():
            raise Exception("Database error")

        monkeypatch.setattr(db.session, "commit", raise_error)

        deleted_count = delete_old_news()

        assert deleted_count == 0
        assert db.session.get(News, news_id) is not None
