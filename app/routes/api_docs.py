from flask_restx import Api, Namespace

from app.routes.blueprint import api_bp


api = Api(
    api_bp,
    title="AI News Summarizer API",
    version="1.0",
    description="API for managing and retrieving AI-processed news",
    doc="/docs",
)

news_ns = Namespace("news", description="News operations")

api.add_namespace(news_ns)
