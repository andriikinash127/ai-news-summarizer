import logging
import time

from datetime import datetime
from zoneinfo import ZoneInfo

from config import Config
from app.services.gemini_service import analyze_news, validate_analysis
from app.services.html_parser import get_article_text
from app.services.rss_parser import get_feed, parse_entries
from app.services.news_selector import select_unique_news
from app.services.news_storage import save_news
from app.models import News, NewsSource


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
            if isinstance(published_at, str):
                published_at = datetime.fromisoformat(published_at)

            published_date = published_at.astimezone(
                KYIV_TIMEZONE
            ).date()

        except (ValueError, TypeError):
            logger.warning(
                "Skipping news with invalid publication date: %s",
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


def fetch_article_text(news_list):
    """Отримує повний текст статей для списку новин."""
    news_with_text = []
    previous_source = None
    total = len(news_list)

    for index, news in enumerate(news_list, start=1):
        current_source = news.get("source")

        if current_source == "Suspilne" and previous_source == "Suspilne":
            time.sleep(2)

        logger.info(
            "Fetching article %s/%s: %s",
            index,
            total,
            news["url"],
        )

        article_text = get_article_text(news["url"])
        previous_source = current_source

        if not article_text:
            logger.warning(
                "Skipping news because article text is unavailable: %s",
                news["url"],
            )
            continue

        news_data = news.copy()
        news_data["original_text"] = article_text
        news_with_text.append(news_data)

        logger.info(
            "Article fetched successfully: %s/%s",
            index,
            total,
        )

    return news_with_text


def filter_existing_news(news_list):
    """Залишає новини, яких ще немає в базі даних."""
    if not news_list:
        return []

    urls = [news["url"] for news in news_list]

    existing_news = (
        News.query.with_entities(News.url)
        .filter(News.url.in_(urls))
        .all()
    )

    existing_urls = {url for (url,) in existing_news}

    return [
        news for news in news_list
        if news["url"] not in existing_urls
    ]


def analyze_news_list(news_list):
    """Виконує AI-аналіз списку новин."""
    analyzed_news = []

    for index, news in enumerate(news_list, start=1):
        logger.info(
            "Analyzing news %s/%s: %s",
            index,
            len(news_list),
            news["url"],
        )

        analysis = analyze_news(
            news["title"],
            news["original_text"],
        )

        if not validate_analysis(analysis):
            logger.warning(
                "Skipping news because AI analysis is invalid: %s",
                news["url"],
            )
            continue

        if not analysis["is_important"]:
            logger.info(
                "Skipping unimportant news: %s",
                news["url"],
            )
            continue

        news_data = news.copy()
        news_data["analysis"] = analysis
        analyzed_news.append(news_data)

    return analyzed_news


def select_unique_important_news(news_list):
    """Залишає важливі новини, які описують різні події."""
    return select_unique_news(news_list)


def add_source_ids(news_list):
    """Додає ID джерела до кожної новини."""
    if not news_list:
        return []

    news_with_source_ids = []

    sources = NewsSource.query.all()
    sources_by_name = {
        source.name: source.id
        for source in sources
    }

    for news in news_list:
        source_id = sources_by_name.get(news["source"])

        if source_id is None:
            logger.warning(
                "News source not found: %s",
                news["source"],
            )
            continue

        news_data = news.copy()
        news_data["source_id"] = source_id
        news_with_source_ids.append(news_data)

    return news_with_source_ids


def save_processed_news(news_list):
    """Зберігає відібрані новини в базу даних."""
    saved_news = []

    for news in news_list:
        saved = save_news(news, news["analysis"])

        if saved:
            saved_news.append(saved)

    return saved_news


def process_news(news_list):
    """Виконує повний цикл обробки новин."""
    logger.info("Starting news processing: %s news", len(news_list))

    news_list = filter_today_news(news_list)
    logger.info("News published today: %s", len(news_list))

    news_list = filter_existing_news(news_list)
    logger.info("New news after filtering existing: %s", len(news_list))

    news_list = fetch_article_text(news_list)
    logger.info("News with article text: %s", len(news_list))

    news_list = analyze_news_list(news_list)
    logger.info("Important news after AI analysis: %s", len(news_list))

    news_list = select_unique_important_news(news_list)
    logger.info("Unique important news: %s", len(news_list))

    news_list = add_source_ids(news_list)
    logger.info("News with source IDs: %s", len(news_list))

    saved_news = save_processed_news(news_list)
    logger.info("News processing completed. Saved: %s", len(saved_news))

    return saved_news
