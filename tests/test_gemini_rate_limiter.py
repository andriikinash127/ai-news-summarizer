
from unittest.mock import patch

from app.services.gemini_rate_limiter import (
    RATE_LIMIT_INTERVAL_MS,
    wait_for_gemini_request,
)


@patch("app.services.gemini_rate_limiter.time.sleep")
@patch("app.services.gemini_rate_limiter.redis_client.eval")
def test_wait_for_gemini_request_without_delay(
    mock_eval,
    mock_sleep,
):
    mock_eval.return_value = 0

    wait_for_gemini_request()

    mock_sleep.assert_not_called()


@patch("app.services.gemini_rate_limiter.time.sleep")
@patch("app.services.gemini_rate_limiter.redis_client.eval")
def test_wait_for_gemini_request_with_delay(
    mock_eval,
    mock_sleep,
):
    mock_eval.return_value = 5000

    wait_for_gemini_request()

    mock_sleep.assert_called_once_with(5)


@patch("app.services.gemini_rate_limiter.time.sleep")
@patch("app.services.gemini_rate_limiter.redis_client.eval")
def test_wait_for_gemini_request_with_partial_delay(
    mock_eval,
    mock_sleep,
):
    mock_eval.return_value = 2500

    wait_for_gemini_request()

    mock_sleep.assert_called_once_with(2.5)


@patch("app.services.gemini_rate_limiter.redis_client.eval")
def test_wait_for_gemini_request_uses_correct_interval(mock_eval):
    mock_eval.return_value = 0

    wait_for_gemini_request()

    args = mock_eval.call_args.args

    assert args[1] == 1
    assert args[2] == "gemini:next_request"
    assert args[3] == RATE_LIMIT_INTERVAL_MS
