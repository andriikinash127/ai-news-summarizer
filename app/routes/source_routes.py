from flask import jsonify, request

from app.extensions import db
from app.models import NewsSource
from app.routes.blueprint import api_bp


@api_bp.route("/sources", methods=["GET"])
def get_sources():
    """
    Get all news sources
    ---
    tags:
      - Sources
    summary: Get all news sources
    responses:
      200:
        description: List of news sources
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
              name:
                type: string
              rss_url:
                type: string
              is_active:
                type: boolean
    """
    sources = NewsSource.query.all()

    result = []

    for source in sources:
        result.append(
            {
                "id": source.id,
                "name": source.name,
                "rss_url": source.rss_url,
                "is_active": source.is_active,
            }
        )

    return jsonify(result), 200


@api_bp.route("/sources", methods=["POST"])
def create_source():
    """
    Create a news source
    ---
    tags:
      - Sources
    summary: Add a new news source
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - rss_url
          properties:
            name:
              type: string
              example: BBC News
            rss_url:
              type: string
              example: https://feeds.bbci.co.uk/news/rss.xml
    responses:
      201:
        description: Source created successfully
      400:
        description: Request body or required fields are missing
      409:
        description: Source already exists
      500:
        description: Failed to create source
    """
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    name = data.get("name")
    rss_url = data.get("rss_url")

    if not name or not rss_url:
        return jsonify({
            "error": "Both name and rss_url are required"
        }), 400

    existing_source = NewsSource.query.filter_by(
        rss_url=rss_url
    ).first()

    if existing_source:
        return jsonify({"error": "Source already exists"}), 409

    source = NewsSource(
        name=name,
        rss_url=rss_url,
    )

    try:
        db.session.add(source)
        db.session.commit()

        return jsonify({
            "id": source.id,
            "name": source.name,
            "rss_url": source.rss_url,
            "is_active": source.is_active,
        }), 201

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to create source"}), 500


@api_bp.route("/sources/<int:source_id>", methods=["DELETE"])
def delete_source(source_id):
    """
    Delete a news source
    ---
    tags:
      - Sources
    summary: Delete a news source by ID
    parameters:
      - name: source_id
        in: path
        type: integer
        required: true
        description: News source ID
    responses:
      200:
        description: Source deleted successfully
      404:
        description: Source not found
      409:
        description: Cannot delete source with associated news
      500:
        description: Failed to delete source
    """
    source = db.session.get(NewsSource, source_id)

    if not source:
        return jsonify({"error": "Source not found"}), 404

    if source.news:
        return jsonify({
            "error": "Cannot delete source because it has associated news"
        }), 409

    try:
        db.session.delete(source)
        db.session.commit()

        return jsonify({"message": "Source deleted successfully"}), 200

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to delete source"}), 500
