
import logging

from app.services.news_deduplication import are_news_duplicates

logger = logging.getLogger(__name__)


def select_unique_news(news_list):
    """Відбирає унікальні новини серед переданого списку."""
    selected_news = []

    for news in news_list:
        is_duplicate = False
        comparison_failed = False

        for selected in selected_news:
            result = are_news_duplicates(selected, news)

            if result is None:
                comparison_failed = True
                break

            if result:
                is_duplicate = True
                break

        if comparison_failed:
            logger.warning(
                "Skipping news because comparison failed: %s",
                news["url"],
            )
            continue

        if is_duplicate:
            logger.info("Duplicate news skipped: %s", news["url"])
            continue

        selected_news.append(news)

    return selected_news
