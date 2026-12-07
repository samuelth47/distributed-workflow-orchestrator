import pytest

from app.services.tasks import TaskExecutionError, execute_task


def test_echo_returns_payload() -> None:
    assert execute_task("echo", {"hello": "world"}, 1) == {"echo": {"hello": "world"}}


def test_flaky_task_succeeds_after_configured_failures() -> None:
    with pytest.raises(TaskExecutionError):
        execute_task("flaky", {"failures_before_success": 1}, 1)
    assert execute_task("flaky", {"failures_before_success": 1}, 2)["attempt"] == 2


def test_unknown_task_fails_cleanly() -> None:
    with pytest.raises(TaskExecutionError, match="unsupported task_type"):
        execute_task("not-real", {}, 1)

