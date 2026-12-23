from flask import Flask

from config import Config
from app.extensions import db
from celery_app import init_celery


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    init_celery(app)

    @app.route("/health")
    def health_check():
        return {"status": "ok"}, 200

    return app
