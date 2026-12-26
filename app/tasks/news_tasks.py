from celery_app import celery_app
from celery import chain
from app.services.news_cleanup import delete_old_news
from app.services.news_processor import collect_rss_news, process_news
from app.services.news_publisher import publish_news


@celery_app.task(
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
)
def fetch_news():
    return collect_rss_news()


@celery_app.task(
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
)
def process_news_task(news_list):
    saved_news = process_news(news_list)

    for news in saved_news:
        publish_news_task.delay(news.id)

    return len(saved_news)


@celery_app.task
def fetch_and_process_news():
    workflow = chain(
        fetch_news.s(),
        process_news_task.s(),
    )
    result = workflow.apply_async()

    return result.id


@celery_app.task
def cleanup_old_news():
    return delete_old_news()


@celery_app.task(
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
)
def publish_news_task(news_id):
    return publish_news(news_id)
