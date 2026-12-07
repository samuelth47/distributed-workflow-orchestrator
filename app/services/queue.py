import json
from uuid import UUID

import redis

from app.core.config import get_settings


class JobQueue:
    def __init__(self, client: redis.Redis | None = None) -> None:
        settings = get_settings()
        self.client = client or redis.Redis.from_url(settings.redis_url, decode_responses=True)
        self.queue_name = settings.queue_name

    def enqueue(self, job_id: UUID) -> None:
        self.client.rpush(self.queue_name, json.dumps({"job_id": str(job_id)}))

    def dequeue(self, timeout: int = 5) -> UUID | None:
        item = self.client.blpop(self.queue_name, timeout=timeout)
        if not item:
            return None
        _, raw = item
        return UUID(json.loads(raw)["job_id"])

