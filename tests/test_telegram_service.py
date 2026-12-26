import requests
from unittest.mock import Mock, patch

from app import create_app

from app.services.telegram_service import send_telegram_message


@patch("app.services.telegram_service.requests.post")
def test_send_telegram_message_success(mock_post):
    app = create_app()
    mock_response = Mock()
    mock_response.json.return_value = {
        "ok": True,
        "result": {
            "message_id": 123,
            "chat": {"id": -1001234567890},
        },
    }
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    with app.app_context():
        app.config["TELEGRAM_BOT_TOKEN"] = "test-token"
        app.config["TELEGRAM_CHANNEL_ID"] = "-1001234567890"

        result = send_telegram_message("Test message")

    assert result["message_id"] == 123

    mock_post.assert_called_once_with(
        "https://api.telegram.org/bottest-token/sendMessage",
        json={
            "chat_id": "-1001234567890",
            "text": "Test message",
            "parse_mode": "HTML",
        },
        timeout=10,
    )


@patch("app.services.telegram_service.requests.post")
def test_send_telegram_message_request_error(mock_post):
    app = create_app()
    mock_post.side_effect = requests.RequestException("Connection error")

    with app.app_context():
        app.config["TELEGRAM_BOT_TOKEN"] = "test-token"
        app.config["TELEGRAM_CHANNEL_ID"] = "-1001234567890"

        result = send_telegram_message("Test message")

    assert result is None


@patch("app.services.telegram_service.requests.post")
def test_send_telegram_message_api_error(mock_post):
    app = create_app()
    mock_response = Mock()
    mock_response.json.return_value = {
        "ok": False,
        "description": "Bot was blocked by the user",
    }
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    with app.app_context():
        app.config["TELEGRAM_BOT_TOKEN"] = "test-token"
        app.config["TELEGRAM_CHANNEL_ID"] = "-1001234567890"

        result = send_telegram_message("Test message")

    assert result is None
