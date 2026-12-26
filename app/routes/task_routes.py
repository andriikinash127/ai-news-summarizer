from flask import jsonify

from app.routes.blueprint import api_bp
from app.tasks.news_tasks import fetch_and_process_news
from celery_app import celery_app


@api_bp.route("/tasks/collect", methods=["POST"])
def start_news_collection():
    """
    Start news collection
    ---
    tags:
      - Tasks
    summary: Start news collection and processing
    description: Starts an asynchronous Celery task to fetch and process news.
    responses:
      202:
        description: News collection started
        schema:
          type: object
          properties:
            message:
              type: string
              example: News collection started
            task_id:
              type: string
              example: 123e4567-e89b-12d3-a456-426614174000
    """
    task = fetch_and_process_news.delay()

    return jsonify({
        "message": "News collection started",
        "task_id": task.id,
    }), 202


@api_bp.route("/tasks/<task_id>", methods=["GET"])
def get_task_status(task_id):
    """
    Get task status
    ---
    tags:
      - Tasks
    summary: Get Celery task status
    parameters:
      - name: task_id
        in: path
        type: string
        required: true
        description: Celery task ID
    responses:
      200:
        description: Task status retrieved successfully
        schema:
          type: object
          properties:
            task_id:
              type: string
            status:
              type: string
              example: SUCCESS
            result:
              type: string
            error:
              type: string
    """
    task = celery_app.AsyncResult(task_id)

    result = {
        "task_id": task_id,
        "status": task.status,
    }

    if task.ready():
        if task.successful():
            result["result"] = task.result
        else:
            result["error"] = str(task.result)

    return jsonify(result), 200
