
import logging

import requests
from bs4 import BeautifulSoup


logger = logging.getLogger(__name__)


def get_html(url):
    """Завантажує HTML-сторінку за переданою URL-адресою."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        return response.text

    except requests.RequestException:
        logger.exception("Failed to retrieve HTML page: %s", url)
        return None


def get_article_text(url):
    """Отримує основний текст новинної статті."""
    html = get_html(url)

    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")
    article = soup.find("article")

    if not article:
        logger.warning("Article content not found: %s", url)
        return None

    for element in article.find_all(
        ["script", "style", "nav", "footer", "aside"]
    ):
        element.decompose()

    paragraphs = []

    for element in article.find_all(["p", "li"]):
        text = element.get_text(" ", strip=True)

        if not text:
            continue

        if text.startswith("Підписуйтесь"):
            continue

        if text.startswith("With reporting from"):
            continue

        if text.startswith("Copyright"):
            continue

        paragraphs.append(text)

    article_text = "\n\n".join(paragraphs)

    if not article_text:
        logger.warning("Article text is empty: %s", url)
        return None

    return article_text
