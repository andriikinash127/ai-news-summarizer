from app.routes.blueprint import api_bp as api_bp
from app.routes import news_routes as news_routes
from app.routes import source_routes as source_routes
from app.routes import task_routes as task_routes
from app.routes import stats_routes as stats_routes
from app.routes import api_docs as api_docs

__all__ = [
    "api_bp",
    "news_routes",
    "source_routes",
    "task_routes",
    "stats_routes",
    "api_docs",
]
