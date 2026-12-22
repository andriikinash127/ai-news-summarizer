from app.extensions import db
from app.models import News

import logging

logger = logging.getLogger(__name__)


def news_exists(url):
    """Перевіряє, чи є новина з таким URL у базі даних."""
    return News.query.filter_by(url=url).first() is not None


def save_news(news_data):
    """Зберігає новину в базі даних."""
    if news_exists(news_data["url"]):
        return None

    try:
        news = News(
            source_id=news_data["source_id"],
            original_title=news_data["title"],
            url=news_data["url"],
            original_text=news_data["original_text"],
            published_at=news_data.get("published_at"),
            status="pending",
        )

        db.session.add(news)
        db.session.commit()

        return news

    except Exception:
        db.session.rollback()
        logger.exception("Failed to save news: %s", news_data["url"])
        return None
