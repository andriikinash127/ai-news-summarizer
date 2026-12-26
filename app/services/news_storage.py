import logging

from app.extensions import db
from app.models import News, NewsCategory
from app.services.gemini_service import validate_analysis

logger = logging.getLogger(__name__)


def news_exists(url):
    """Перевіряє, чи є новина з таким URL у базі даних."""
    return News.query.filter_by(url=url).first() is not None


def save_news(news_data, analysis):
    """Зберігає новину разом із результатами AI-аналізу."""
    if news_exists(news_data["url"]):
        return None

    if not validate_analysis(analysis):
        logger.warning("Invalid AI analysis for news: %s", news_data["url"])
        return None

    if not analysis["is_important"]:
        return None

    try:
        category = NewsCategory.query.filter_by(
            name=analysis["category"]
        ).first()

        if not category:
            logger.error(
                "Category not found: %s",
                analysis["category"],
            )
            return None

        news = News(
            source_id=news_data["source_id"],
            category_id=category.id,
            original_title=news_data["title"],
            translated_title=analysis["translated_title"],
            importance_score=analysis["importance_score"],
            url=news_data["url"],
            original_text=news_data["original_text"],
            ai_summary=analysis["summary"],
            key_facts=analysis["key_facts"],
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
