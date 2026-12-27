from app.extensions import db
from app.models import News, NewsSource, Publication


def test_get_stats_returns_empty_statistics(client):
    response = client.get("/api/stats")

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_news"] == 0
    assert data["news_by_category"] == {
        "Politics": 0,
        "Economy": 0,
        "Technology": 0,
        "Science": 0,
        "Health": 0,
        "World": 0,
        "Ukraine": 0,
        "Sports": 0,
        "Environment": 0,
    }
    assert data["news_by_status"] == {}
    assert data["active_sources"] == 1
    assert data["published_news"] == 0


def test_get_stats_returns_correct_statistics(client, app):
    with app.app_context():
        source = NewsSource.query.filter_by(
            name="Test Source"
        ).first()

        politics = News(
            source_id=source.id,
            category_id=1,
            original_title="Politics news",
            url="https://example.com/politics",
            original_text="Politics article.",
            status="pending",
        )

        economy = News(
            source_id=source.id,
            category_id=2,
            original_title="Economy news",
            url="https://example.com/economy",
            original_text="Economy article.",
            status="processed",
        )

        db.session.add_all([politics, economy])
        db.session.commit()

        publication = Publication(
            news_id=politics.id,
            telegram_message_id=123,
            status="published",
        )

        db.session.add(publication)
        db.session.commit()

        response = client.get("/api/stats")

        assert response.status_code == 200

        data = response.get_json()

        assert data["total_news"] == 2
        assert data["news_by_category"]["Politics"] == 1
        assert data["news_by_category"]["Economy"] == 1
        assert data["news_by_status"] == {
            "pending": 1,
            "processed": 1,
        }
        assert data["active_sources"] == 1
        assert data["published_news"] == 1
