from flask import Flask, jsonify
from flasgger import Swagger
from werkzeug.exceptions import HTTPException

from config import Config
from app.extensions import db
from app.routes import api_bp
from celery_app import init_celery


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    Swagger(app)

    db.init_app(app)
    init_celery(app)
    app.register_blueprint(api_bp)

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return jsonify({
            "error": error.name,
            "message": error.description,
        }), error.code

    @app.errorhandler(Exception)
    def handle_server_error(error):
        app.logger.exception("Unhandled exception: %s", error)

        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
        }), 500

    @app.route("/health")
    def health_check():
        return {"status": "ok"}, 200

    return app
