import pytest

from types import SimpleNamespace
from unittest.mock import patch

from app.tasks.news_tasks import process_news_task, publish_news_task


@patch("app.tasks.news_tasks.publish_news_task.delay")
@patch("app.tasks.news_tasks.process_news")
def test_process_news_task_sends_saved_news_to_telegram(
    mock_process,
    mock_publish,
):
    news_list = [{"title": "Test news"}]

    saved_news = [
        SimpleNamespace(id=1),
        SimpleNamespace(id=2),
    ]

    mock_process.return_value = saved_news

    result = process_news_task(news_list)

    assert result == 2

    mock_process.assert_called_once_with(news_list)

    assert mock_publish.call_count == 2
    mock_publish.assert_any_call(1)
    mock_publish.assert_any_call(2)


@patch("app.tasks.news_tasks.publish_news")
def test_publish_news_task_calls_publish_news(mock_publish):
    news_id = 1
    mock_publish.return_value = True

    result = publish_news_task(news_id)

    assert result is True
    mock_publish.assert_called_once_with(news_id)


@patch("app.tasks.news_tasks.publish_news")
def test_publish_news_task_raises_error_when_publication_fails(
    mock_publish,
):
    mock_publish.side_effect = RuntimeError("Telegram error")

    with pytest.raises(RuntimeError, match="Telegram error"):
        publish_news_task(1)

    mock_publish.assert_called_once_with(1)


def test_publish_news_task_has_retry_configuration():
    assert publish_news_task.max_retries == 3
    assert Exception in publish_news_task.autoretry_for
    assert publish_news_task.retry_backoff is True
