import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.extensions import db
from app.models import News


logger = logging.getLogger(__name__)


def delete_old_news():
    """Видаляє новини, опубліковані понад 7 днів тому."""

    cutoff_date = datetime.now(ZoneInfo("Europe/Kyiv")) - timedelta(days=7)

    try:
        deleted_count = News.query.filter(
            News.published_at < cutoff_date
        ).delete(synchronize_session=False)

        db.session.commit()

        logger.info("Deleted %s old news", deleted_count)

        return deleted_count

    except Exception:
        db.session.rollback()
        logger.exception("Failed to delete old news")
        return 0
