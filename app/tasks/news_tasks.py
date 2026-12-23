from celery_app import celery_app
from app.services.news_processor import collect_rss_news, process_news


@celery_app.task
def test_task():
    return "Celery is working!"


@celery_app.task
def fetch_news():
    return collect_rss_news()


@celery_app.task
def process_news_task(news_list):
    return process_news(news_list)
