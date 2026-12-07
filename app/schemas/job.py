from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    task_type: str = Field(min_length=1, max_length=80, examples=["echo"])
    payload: dict[str, Any] = Field(default_factory=dict)
    max_retries: int = Field(default=3, ge=0, le=10)


class JobAttemptRead(BaseModel):
    id: int
    attempt_number: int
    status: str
    error_message: str | None = None
    started_at: datetime
    finished_at: datetime | None = None

    model_config = {"from_attributes": True}


class JobRead(BaseModel):
    id: UUID
    task_type: str
    payload: dict[str, Any]
    status: str
    max_retries: int
    attempt_count: int
    result: dict[str, Any] | None = None
    error_message: str | None = None
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    attempts: list[JobAttemptRead] = Field(default_factory=list)

    model_config = {"from_attributes": True}

