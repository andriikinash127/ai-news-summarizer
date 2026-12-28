
import os

from celery import Celery
from celery.schedules import crontab
from celery.signals import task_postrun, task_prerun


redis_url = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0",
)

celery_app = Celery(
    "ai_news_summarizer",
    broker=redis_url,
    backend=redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Kyiv",
    enable_utc=True,
    imports=("app.tasks.news_tasks",),
    beat_schedule={
        "fetch-news-every-3-hours": {
            "task": "app.tasks.news_tasks.fetch_and_process_news",
            "schedule": 10800.0,
        },
        "cleanup-old-news-daily": {
            "task": "app.tasks.news_tasks.cleanup_old_news",
            "schedule": crontab(hour=3, minute=0),
        },
    },
    worker_hijack_root_logger=False,
    worker_log_format=(
        "[%(asctime)s: %(levelname)s/%(processName)s] %(message)s"
    ),
    worker_task_log_format=(
        "[%(asctime)s: %(levelname)s/%(processName)s] "
        "[%(task_name)s(%(task_id)s)] %(message)s"
    ),
)


def init_celery(app):
    celery_app.conf.update(app.config)

    contexts = {}

    def push_app_context(task_id, task, **kwargs):
        context = app.app_context()
        context.push()
        contexts[task_id] = context

    def pop_app_context(task_id, task, **kwargs):
        context = contexts.pop(task_id, None)

        if context is not None:
            context.pop()

    task_prerun.connect(
        push_app_context,
        weak=False,
        dispatch_uid="push_flask_app_context",
    )

    task_postrun.connect(
        pop_app_context,
        weak=False,
        dispatch_uid="pop_flask_app_context",
    )

    return celery_app
