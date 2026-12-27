from unittest.mock import Mock, patch


@patch("app.routes.task_routes.fetch_and_process_news.delay")
def test_start_news_collection(mock_delay, client):
    mock_task = Mock()
    mock_task.id = "test-task-id"
    mock_delay.return_value = mock_task

    response = client.post("/api/tasks/collect")

    assert response.status_code == 202

    data = response.get_json()

    assert data["message"] == "News collection started"
    assert data["task_id"] == "test-task-id"

    mock_delay.assert_called_once_with()


@patch("app.routes.task_routes.celery_app.AsyncResult")
def test_get_task_status_pending(mock_async_result, client):
    mock_task = Mock()
    mock_task.status = "PENDING"
    mock_task.ready.return_value = False

    mock_async_result.return_value = mock_task

    response = client.get("/api/tasks/test-task-id")

    assert response.status_code == 200

    data = response.get_json()

    assert data["task_id"] == "test-task-id"
    assert data["status"] == "PENDING"
    assert "result" not in data
    assert "error" not in data

    mock_async_result.assert_called_once_with("test-task-id")


@patch("app.routes.task_routes.celery_app.AsyncResult")
def test_get_task_status_success(mock_async_result, client):
    mock_task = Mock()
    mock_task.status = "SUCCESS"
    mock_task.ready.return_value = True
    mock_task.successful.return_value = True
    mock_task.result = 5

    mock_async_result.return_value = mock_task

    response = client.get("/api/tasks/test-task-id")

    assert response.status_code == 200

    data = response.get_json()

    assert data["task_id"] == "test-task-id"
    assert data["status"] == "SUCCESS"
    assert data["result"] == 5
    assert "error" not in data


@patch("app.routes.task_routes.celery_app.AsyncResult")
def test_get_task_status_failure(mock_async_result, client):
    mock_task = Mock()
    mock_task.status = "FAILURE"
    mock_task.ready.return_value = True
    mock_task.successful.return_value = False
    mock_task.result = Exception("Task failed")

    mock_async_result.return_value = mock_task

    response = client.get("/api/tasks/test-task-id")

    assert response.status_code == 200

    data = response.get_json()

    assert data["task_id"] == "test-task-id"
    assert data["status"] == "FAILURE"
    assert data["error"] == "Task failed"
    assert "result" not in data


@patch("app.routes.task_routes.celery_app.AsyncResult")
def test_get_task_status_started(mock_async_result, client):
    mock_task = Mock()
    mock_task.status = "STARTED"
    mock_task.ready.return_value = False

    mock_async_result.return_value = mock_task

    response = client.get("/api/tasks/test-task-id")

    assert response.status_code == 200

    data = response.get_json()

    assert data["task_id"] == "test-task-id"
    assert data["status"] == "STARTED"
    assert "result" not in data
    assert "error" not in data
