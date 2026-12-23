import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from config import Config
from app.services.rss_parser import get_feed, parse_entries

logger = logging.getLogger(__name__)

KYIV_TIMEZONE = ZoneInfo("Europe/Kyiv")


def filter_today_news(news_list):
    """Залишає новини, опубліковані сьогодні за київським часом."""
    today = datetime.now(KYIV_TIMEZONE).date()
    today_news = []

    for news in news_list:
        published_at = news.get("published_at")

        if not published_at:
            continue

        try:
            published_date = datetime.fromisoformat(
                published_at
            ).astimezone(KYIV_TIMEZONE).date()
        except (ValueError, TypeError):
            logger.warning(
                "Invalid publication date: %s",
                news.get("url"),
            )
            continue

        if published_date == today:
            today_news.append(news)

    return today_news


def collect_rss_news():
    """Збирає новини з усіх налаштованих RSS-джерел."""
    all_news = []

    for source in Config.RSS_FEEDS:
        feed = get_feed(source["url"])
        news = parse_entries(feed, source["name"])
        all_news.extend(news)

    return all_news
