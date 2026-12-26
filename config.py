import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")

    RSS_FEEDS = [
        {
            "name": "BBC",
            "url": "https://feeds.bbci.co.uk/news/rss.xml",
        },
        {
            "name": "Suspilne",
            "url": "https://suspilne.media/rss/all.rss",
        },
        {
            "name": "Ukrainska Pravda",
            "url": "https://www.pravda.com.ua/rss/view_news/",
        },
    ]
