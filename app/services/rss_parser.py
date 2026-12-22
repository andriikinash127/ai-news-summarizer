import logging
import feedparser
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def get_feed(url):
    """Отримує RSS-стрічку за переданою URL-адресою."""
    try:
        feed = feedparser.parse(url)

        if getattr(feed, "status", 200) >= 400:
            logger.error("RSS source returned HTTP error: %s", url)
            return None

        if feed.bozo and not feed.entries:
            logger.error("Failed to parse RSS feed: %s", url)
            return None

        return feed

    except Exception:
        logger.exception("Error while retrieving RSS feed: %s", url)
        return None


def parse_published_date(entry):
    """Перетворює дату RSS у формат ISO 8601."""
    published = entry.get("published_parsed")

    if published is None:
        return None

    published_date = datetime(*published[:6], tzinfo=timezone.utc)

    return published_date.isoformat()


def parse_entries(feed, source_name):
    """Перетворює RSS-записи на єдиний формат."""
    if feed is None:
        return []

    news_list = []

    for entry in feed.entries:
        title = entry.get("title")
        url = entry.get("link")

        if not title or not url:
            logger.warning(
                "Skipping news without title or URL: %s",
                source_name,
            )
            continue

        news = {
            "source": source_name,
            "title": title,
            "url": url,
            "published_at": parse_published_date(entry),
            "summary": entry.get("summary"),
        }

        news_list.append(news)

    return news_list
