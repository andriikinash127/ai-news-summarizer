import pytest

from app import create_app
from app.extensions import db
from app.models import NewsCategory, NewsSource


class TestConfig:
    TESTING = True
    SECRET_KEY = "test-secret-key"
    SQLALCHEMY_DATABASE_URI = (
        "postgresql+psycopg://localhost/ai_news_summarizer_test"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture
def app():
    app = create_app(TestConfig)

    with app.app_context():
        db.create_all()

        source = NewsSource(
            name="Test Source",
            rss_url="https://example.com/rss",
        )

        categories = [
            NewsCategory(name="Politics"),
            NewsCategory(name="Economy"),
            NewsCategory(name="Technology"),
            NewsCategory(name="Science"),
            NewsCategory(name="Health"),
            NewsCategory(name="World"),
            NewsCategory(name="Ukraine"),
            NewsCategory(name="Sports"),
            NewsCategory(name="Environment"),
        ]

        db.session.add(source)
        db.session.add_all(categories)
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
