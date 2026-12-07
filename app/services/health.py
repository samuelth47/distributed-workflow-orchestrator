from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services.queue import JobQueue


def database_is_ready(db: Session) -> bool:
    try:
        db.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


def redis_is_ready(queue: JobQueue) -> bool:
    try:
        return bool(queue.client.ping())
    except Exception:
        return False

