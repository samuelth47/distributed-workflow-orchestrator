import time
from typing import Any


class TaskExecutionError(RuntimeError):
    """An expected task failure that can be retried by the worker."""


def execute_task(task_type: str, payload: dict[str, Any], attempt_number: int) -> dict[str, Any]:
    if task_type == "echo":
        return {"echo": payload}

    if task_type == "sleep":
        seconds = float(payload.get("seconds", 1))
        if seconds < 0 or seconds > 30:
            raise TaskExecutionError("sleep.seconds must be between 0 and 30")
        time.sleep(seconds)
        return {"slept_seconds": seconds}

    if task_type == "flaky":
        failures_before_success = int(payload.get("failures_before_success", 1))
        if attempt_number <= failures_before_success:
            raise TaskExecutionError(f"planned failure on attempt {attempt_number}")
        return {"message": "succeeded after planned failures", "attempt": attempt_number}

    if task_type == "fail":
        raise TaskExecutionError(str(payload.get("message", "task requested failure")))

    raise TaskExecutionError(f"unsupported task_type: {task_type}")

