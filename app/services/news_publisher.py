import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from app.extensions import db
from app.models import News, Publication
from app.services.telegram_formatter import format_news_message
from app.services.telegram_service import send_telegram_message


logger = logging.getLogger(__name__)


def publish_news(news_id):
    """Публікує новину в Telegram та зберігає результат у базі."""

    news = db.session.get(News, news_id)

    if not news:
        logger.warning("News not found: %s", news_id)
        return None

    publication = Publication.query.filter_by(
        news_id=news.id,
    ).first()

    if publication and publication.status == "published":
        logger.info("News already published: %s", news_id)
        return {
            "news_id": publication.news_id,
            "status": publication.status,
            "telegram_message_id": publication.telegram_message_id,
        }
    if not publication:
        publication = Publication(
            news_id=news.id,
            status="pending",
        )
        db.session.add(publication)

    else:
        publication.status = "pending"

    message = format_news_message(news)
    result = send_telegram_message(message)

    if not result:
        publication.status = "failed"
        db.session.commit()

        logger.error("Failed to publish news: %s", news_id)
        raise RuntimeError(f"Failed to publish news: {news_id}")

    publication.telegram_message_id = result["message_id"]
    publication.published_at = datetime.now(ZoneInfo("Europe/Kyiv"))
    publication.status = "published"

    try:
        db.session.commit()
        logger.info("News published successfully: %s", news_id)
        return {
            "news_id": publication.news_id,
            "status": publication.status,
            "telegram_message_id": publication.telegram_message_id,
        }
    except Exception:
        db.session.rollback()
        logger.error(
            "Failed to publish news: %s (%s)",
            news_id,
            news.url,
        )
        return None
