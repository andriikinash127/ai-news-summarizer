from app.extensions import db
from app.models import News


def create_news(
    source_id=1,
    category_id=1,
    original_title="Test news",
    importance_score=8,
    url="https://example.com/test-news",
):
    news = News(
        source_id=source_id,
        category_id=category_id,
        original_title=original_title,
        translated_title="Тестова новина",
        importance_score=importance_score,
        url=url,
        original_text="Test article text.",
        ai_summary="Test summary.",
        key_facts=["Fact 1", "Fact 2"],
        status="pending",
    )

    db.session.add(news)
    db.session.commit()

    return news


def test_get_news_returns_list(client, app):
    with app.app_context():
        news = create_news()

        response = client.get("/api/news")

        assert response.status_code == 200

        data = response.get_json()

        assert len(data) == 1
        assert data[0]["id"] == news.id
        assert data[0]["original_title"] == "Test news"
        assert data[0]["translated_title"] == "Тестова новина"
        assert data[0]["importance_score"] == 8


def test_get_news_filters_by_category(client, app):
    with app.app_context():
        news = create_news()

        response = client.get("/api/news?category=Politics")

        assert response.status_code == 200

        data = response.get_json()

        assert len(data) == 1
        assert data[0]["id"] == news.id
        assert data[0]["category"] == "Politics"


def test_get_news_filters_by_min_importance(client, app):
    with app.app_context():
        create_news(
            original_title="Important news",
            importance_score=9,
            url="https://example.com/important",
        )
        create_news(
            original_title="Less important news",
            importance_score=4,
            url="https://example.com/less-important",
        )

        response = client.get("/api/news?min_importance=7")

        assert response.status_code == 200

        data = response.get_json()

        assert len(data) == 1
        assert data[0]["original_title"] == "Important news"


def test_get_news_returns_400_for_non_integer_min_importance(
    client,
):
    response = client.get("/api/news?min_importance=abc")

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "min_importance must be an integer"
    )


def test_get_news_returns_400_for_min_importance_out_of_range(
    client,
):
    response = client.get("/api/news?min_importance=11")

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "min_importance must be between 1 and 10"
    )


def test_get_news_returns_404_for_unknown_category(client):
    response = client.get("/api/news?category=Unknown")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Category not found"


def test_get_news_returns_empty_list_when_no_news_exist(client):
    response = client.get("/api/news")

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_news_by_id_returns_news(client, app):
    with app.app_context():
        news = create_news()

        response = client.get(f"/api/news/{news.id}")

        assert response.status_code == 200

        data = response.get_json()

        assert data["id"] == news.id
        assert data["original_title"] == "Test news"
        assert data["translated_title"] == "Тестова новина"
        assert data["original_text"] == "Test article text."
        assert data["category"] == "Politics"
        assert data["source"] == "Test Source"


def test_get_news_by_id_returns_404_when_news_not_found(client):
    response = client.get("/api/news/999999")

    assert response.status_code == 404
    assert response.get_json()["error"] == "News not found"
