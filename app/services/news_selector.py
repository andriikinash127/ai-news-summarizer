import logging
import re

from app.services.news_deduplication import are_news_duplicates


logger = logging.getLogger(__name__)

SIMILARITY_THRESHOLD = 0.35


def normalize_text(text):
    """Перетворює текст на множину нормалізованих слів."""
    words = re.findall(r"\w+", text.lower())
    return set(words)


def calculate_similarity(first_text, second_text):
    """Обчислює схожість двох текстів за спільними словами."""
    first_words = normalize_text(first_text)
    second_words = normalize_text(second_text)

    if not first_words or not second_words:
        return 0

    common_words = first_words & second_words
    all_words = first_words | second_words

    return len(common_words) / len(all_words)


def get_news_texts(news):
    """Повертає окремі текстові фрагменти новини."""
    analysis = news.get("analysis", {})

    texts = [
        news.get("title", ""),
        analysis.get("translated_title", ""),
        analysis.get("summary", ""),
    ]

    texts.extend(analysis.get("key_facts", []))

    return [text for text in texts if text]


def are_news_similar(first_news, second_news):
    """Перевіряє схожість окремих частин двох новин."""
    first_texts = get_news_texts(first_news)
    second_texts = get_news_texts(second_news)

    for first_text in first_texts:
        for second_text in second_texts:
            similarity = calculate_similarity(
                first_text,
                second_text,
            )

            if similarity >= SIMILARITY_THRESHOLD:
                return True

    return False


def select_unique_news(news_list):
    """Відбирає унікальні новини серед переданого списку."""
    selected_news = []

    for news in news_list:
        is_duplicate = False

        for selected in selected_news:
            if not are_news_similar(selected, news):
                continue

            result = are_news_duplicates(selected, news)

            if result is None:
                logger.warning(
                    "Keeping news because comparison failed: %s",
                    news["url"],
                )
                continue

            if result:
                is_duplicate = True
                logger.info(
                    "Duplicate news skipped: %s",
                    news["url"],
                )
                break

        if not is_duplicate:
            selected_news.append(news)

    return selected_news
