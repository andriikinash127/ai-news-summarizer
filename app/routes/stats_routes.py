from flask import jsonify

from app.models import News, NewsCategory, NewsSource, Publication
from app.routes.blueprint import api_bp


@api_bp.route("/stats", methods=["GET"])
def get_stats():
    """
    Get news statistics
    ---
    tags:
      - Statistics
    summary: Get general news statistics
    responses:
      200:
        description: Statistics retrieved successfully
        schema:
          type: object
          properties:
            total_news:
              type: integer
              example: 100
            news_by_category:
              type: object
              additionalProperties:
                type: integer
            news_by_status:
              type: object
              additionalProperties:
                type: integer
            active_sources:
              type: integer
              example: 3
            published_news:
              type: integer
              example: 50
    """
    total_news = News.query.count()

    news_by_category = {}

    categories = NewsCategory.query.all()

    for category in categories:
        count = News.query.filter_by(
            category_id=category.id
        ).count()

        news_by_category[category.name] = count

    news_by_status = {}

    statuses = (
        News.query.with_entities(News.status)
        .distinct()
        .all()
    )

    for status in statuses:
        count = News.query.filter_by(status=status[0]).count()
        news_by_status[status[0]] = count

    active_sources = NewsSource.query.filter_by(
        is_active=True
    ).count()

    published_news = Publication.query.filter_by(
        status="published"
    ).count()

    return jsonify({
        "total_news": total_news,
        "news_by_category": news_by_category,
        "news_by_status": news_by_status,
        "active_sources": active_sources,
        "published_news": published_news,
    }), 200
