from flask import jsonify, request

from app.extensions import db
from app.models import News, NewsCategory
from app.routes.blueprint import api_bp


@api_bp.route("/news", methods=["GET"])
def get_news():
    """
    Get news list
    ---
    tags:
      - News
    summary: Get all news
    description: Retrieve news with optional filtering by category and importance.
    parameters:
      - name: category
        in: query
        type: string
        required: false
        description: Filter news by category name
      - name: min_importance
        in: query
        type: integer
        required: false
        minimum: 1
        maximum: 10
        description: Minimum importance score
    responses:
      200:
        description: News list retrieved successfully
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
              original_title:
                type: string
              translated_title:
                type: string
              importance_score:
                type: integer
              url:
                type: string
              category:
                type: string
              source:
                type: string
              ai_summary:
                type: string
              key_facts:
                type: array
                items:
                  type: string
              published_at:
                type: string
              status:
                type: string
      400:
        description: Invalid min_importance parameter
      404:
        description: Category not found
    """
    query = News.query

    category_name = request.args.get("category")

    if category_name:
        category = NewsCategory.query.filter_by(name=category_name).first()

        if not category:
            return jsonify({"error": "Category not found"}), 404

        query = query.filter_by(category_id=category.id)

    min_importance = request.args.get("min_importance")

    if min_importance:
        try:
            min_importance = int(min_importance)
        except ValueError:
            return jsonify({
                "error": "min_importance must be an integer"
            }), 400

        if not 1 <= min_importance <= 10:
            return jsonify({
                "error": "min_importance must be between 1 and 10"
            }), 400

        query = query.filter(
            News.importance_score >= min_importance
        )

    news_list = query.all()

    result = []

    for news in news_list:
        result.append(
            {
                "id": news.id,
                "original_title": news.original_title,
                "translated_title": news.translated_title,
                "importance_score": news.importance_score,
                "url": news.url,
                "category": news.category.name if news.category else None,
                "source": news.source.name if news.source else None,
                "ai_summary": news.ai_summary,
                "key_facts": news.key_facts,
                "published_at": (
                    news.published_at.isoformat()
                    if news.published_at else None
                ),
                "status": news.status,
            }
        )

    return jsonify(result), 200


@api_bp.route("/news/<int:news_id>", methods=["GET"])
def get_news_by_id(news_id):
    """
    Get news by ID
    ---
    tags:
      - News
    summary: Get a single news article
    parameters:
      - name: news_id
        in: path
        type: integer
        required: true
        description: News article ID
    responses:
      200:
        description: News article retrieved successfully
        schema:
          type: object
          properties:
            id:
              type: integer
            original_title:
              type: string
            translated_title:
              type: string
            importance_score:
              type: integer
            url:
              type: string
            original_text:
              type: string
            category:
              type: string
            source:
              type: string
            ai_summary:
              type: string
            key_facts:
              type: array
              items:
                type: string
            published_at:
              type: string
            status:
              type: string
      404:
        description: News not found
    """
    news = db.session.get(News, news_id)

    if not news:
        return jsonify({"error": "News not found"}), 404

    return jsonify(
        {
            "id": news.id,
            "original_title": news.original_title,
            "translated_title": news.translated_title,
            "importance_score": news.importance_score,
            "url": news.url,
            "original_text": news.original_text,
            "category": news.category.name if news.category else None,
            "source": news.source.name if news.source else None,
            "ai_summary": news.ai_summary,
            "key_facts": news.key_facts,
            "published_at": (
                news.published_at.isoformat()
                if news.published_at else None
            ),
            "status": news.status,
        }
    ), 200
