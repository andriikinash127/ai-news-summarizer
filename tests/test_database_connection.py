from app.extensions import db
from sqlalchemy import text


def test_database_connection(app):
    with app.app_context():
        result = db.session.execute(text("SELECT 1")).scalar()  # noqa: F821

    assert result == 1
