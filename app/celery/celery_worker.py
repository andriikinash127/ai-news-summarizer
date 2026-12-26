from app import create_app
from celery_app import celery_app


flask_app = create_app()
app = celery_app
