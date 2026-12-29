import json
import logging

from app.services.gemini_service import get_gemini_client, MODEL_NAME
from app.services.gemini_rate_limiter import wait_for_gemini_request


logger = logging.getLogger(__name__)

NEWS_COMPARISON_PROMPT = """
You are a professional news editor.

Compare two news articles and determine whether they describe
the same real-world event.

Consider:
- The main event.
- The people or organizations involved.
- The location.
- The consequences of the event.

Two articles describe the same event if they report on the same
specific occurrence, even if they contain different details.

Do not consider articles duplicates just because they discuss
the same topic, person, organization or ongoing situation.

Return only a JSON object:
{
    "is_duplicate": true
}

The value of is_duplicate must be a boolean.
Return valid JSON without Markdown or explanations.
"""


def are_news_duplicates(first_news, second_news):
    """Перевіряє, чи описують дві новини одну подію."""
    try:
        client = get_gemini_client()

        prompt = f"""
        {NEWS_COMPARISON_PROMPT}

        First news:
        Title: {first_news["title"]}
        Translated title: {first_news["analysis"]["translated_title"]}
        Summary: {first_news["analysis"]["summary"]}
        Key facts: {first_news["analysis"]["key_facts"]}

        Second news:
        Title: {second_news["title"]}
        Translated title: {second_news["analysis"]["translated_title"]}
        Summary: {second_news["analysis"]["summary"]}
        Key facts: {second_news["analysis"]["key_facts"]}
        """

        wait_for_gemini_request()

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

        result = json.loads(response.text)

        if not isinstance(result, dict):
            return None

        is_duplicate = result.get("is_duplicate")

        if not isinstance(is_duplicate, bool):
            return None

        return is_duplicate

    except Exception:
        logger.exception(
            "Failed to compare news: %s and %s",
            first_news.get("url", "unknown"),
            second_news.get("url", "unknown"),
        )
        return None
