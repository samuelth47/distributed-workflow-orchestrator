import pytest
from pydantic import ValidationError

from app.schemas.job import JobCreate


def test_job_request_defaults_are_safe() -> None:
    request = JobCreate(task_type="echo")
    assert request.payload == {}
    assert request.max_retries == 3


def test_job_request_rejects_negative_retries() -> None:
    with pytest.raises(ValidationError):
        JobCreate(task_type="echo", max_retries=-1)

