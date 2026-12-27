from unittest.mock import patch

from app.extensions import db
from app.models import News, NewsSource


def test_get_sources_returns_list(client, app):
    with app.app_context():
        response = client.get("/api/sources")

        assert response.status_code == 200

        data = response.get_json()

        assert len(data) == 1
        assert data[0]["name"] == "Test Source"
        assert data[0]["rss_url"] == "https://example.com/rss"
        assert data[0]["is_active"] is True


def test_get_sources_returns_empty_list(client, app):
    with app.app_context():
        source = NewsSource.query.filter_by(
            name="Test Source"
        ).first()

        db.session.delete(source)
        db.session.commit()

        response = client.get("/api/sources")

        assert response.status_code == 200
        assert response.get_json() == []


def test_create_source_success(client):
    response = client.post(
        "/api/sources",
        json={
            "name": "BBC News",
            "rss_url": "https://example.com/bbc-rss",
        },
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["name"] == "BBC News"
    assert data["rss_url"] == "https://example.com/bbc-rss"
    assert data["is_active"] is True


def test_create_source_returns_400_when_body_is_missing(client):
    response = client.post("/api/sources")

    assert response.status_code == 400
    assert response.get_json()["error"] == "Request body is required"


def test_create_source_returns_400_when_required_fields_are_missing(
    client,
):
    response = client.post(
        "/api/sources",
        json={"name": "BBC News"},
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Both name and rss_url are required"
    )


def test_create_source_returns_409_for_duplicate(client):
    response = client.post(
        "/api/sources",
        json={
            "name": "Duplicate Source",
            "rss_url": "https://example.com/rss",
        },
    )

    assert response.status_code == 409
    assert response.get_json()["error"] == "Source already exists"


@patch("app.routes.source_routes.db.session.commit")
def test_create_source_returns_500_when_commit_fails(
    mock_commit, client
):
    mock_commit.side_effect = Exception("Database error")

    response = client.post(
        "/api/sources",
        json={
            "name": "Failed Source",
            "rss_url": "https://example.com/failed-rss",
        },
    )

    assert response.status_code == 500
    assert response.get_json()["error"] == "Failed to create source"


def test_delete_source_success(client, app):
    with app.app_context():
        source = NewsSource(
            name="Source to delete",
            rss_url="https://example.com/delete-rss",
        )

        db.session.add(source)
        db.session.commit()

        source_id = source.id

        response = client.delete(f"/api/sources/{source_id}")

        assert response.status_code == 200
        assert response.get_json()["message"] == (
            "Source deleted successfully"
        )

        assert db.session.get(NewsSource, source_id) is None


def test_delete_source_returns_404_when_not_found(client):
    response = client.delete("/api/sources/999999")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Source not found"


def test_delete_source_returns_409_when_source_has_news(client, app):
    with app.app_context():
        source = NewsSource.query.filter_by(
            name="Test Source"
        ).first()

        news = News(
            source_id=source.id,
            category_id=1,
            original_title="Test news",
            url="https://example.com/source-news",
            original_text="Test article text.",
            status="pending",
        )

        db.session.add(news)
        db.session.commit()

        response = client.delete(f"/api/sources/{source.id}")

        assert response.status_code == 409
        assert response.get_json()["error"] == (
            "Cannot delete source because it has associated news"
        )


def test_delete_source_returns_500_when_commit_fails(
    client, app
):
    with app.app_context():
        source = NewsSource(
            name="Source with commit error",
            rss_url="https://example.com/commit-error",
        )

        db.session.add(source)
        db.session.commit()

        source_id = source.id

        with patch(
            "app.routes.source_routes.db.session.commit",
            side_effect=Exception("Database error"),
        ):
            response = client.delete(f"/api/sources/{source_id}")

        assert response.status_code == 500
        assert response.get_json()["error"] == (
            "Failed to delete source"
        )
