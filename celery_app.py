from celery import Celery

celery_app = Celery(
    "ai_news_summarizer",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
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
    },
    worker_hijack_root_logger=False,
    worker_log_format=("[%(asctime)s: %(levelname)s/%(processName)s] %(message)s"),
    worker_task_log_format=(
        "[%(asctime)s: %(levelname)s/%(processName)s] "
        "[%(task_name)s(%(task_id)s)] %(message)s"
    ),
)


def init_celery(app):
    class FlaskTask(celery_app.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app.Task = FlaskTask
    celery_app.conf.update(app.config)

    return celery_app
