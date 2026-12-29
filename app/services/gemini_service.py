import json
import logging
from google import genai

from config import Config
from app.services.ai_prompt import CATEGORIES, NEWS_ANALYSIS_PROMPT
from app.services.gemini_rate_limiter import wait_for_gemini_request

MODEL_NAME = "gemini-3.5-flash-lite"

logger = logging.getLogger(__name__)


def get_gemini_client():
    """Створює клієнт для роботи з Gemini API."""
    if not Config.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not configured")

    return genai.Client(api_key=Config.GEMINI_API_KEY)


def analyze_news(title, article_text):
    """Передає новину Gemini для аналізу."""
    client = get_gemini_client()

    prompt = f"""
    {NEWS_ANALYSIS_PROMPT}

    News title:
    {title}

    Article text:
    {article_text}
    """

    try:
        wait_for_gemini_request()

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
    except Exception:
        logger.exception("Gemini API request failed")
        return None

    try:
        return json.loads(response.text)
    except (json.JSONDecodeError, TypeError):
        logger.error(
            "Gemini returned invalid JSON for news: %s",
            title,
        )
        return None


def validate_analysis(data):
    """Перевіряє структуру та значення AI-аналізу."""
    if not isinstance(data, dict):
        return False

    score = data.get("importance_score")

    if not isinstance(score, int) or isinstance(score, bool):
        return False

    if not 1 <= score <= 10:
        return False

    if not isinstance(data.get("is_important"), bool):
        return False

    if data["is_important"] != (score >= 7):
        return False

    if data.get("category") not in CATEGORIES:
        return False

    translated_title = data.get("translated_title")

    if not isinstance(translated_title, str) or not translated_title.strip():
        return False

    if not isinstance(data.get("summary"), str) or not data["summary"].strip():
        return False

    key_facts = data.get("key_facts")

    if not isinstance(key_facts, list) or not key_facts:
        return False

    if not all(
        isinstance(fact, str) and fact.strip()
        for fact in key_facts
    ):
        return False

    return True
