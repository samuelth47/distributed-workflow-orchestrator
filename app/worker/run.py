import logging

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import Base, SessionLocal, engine
from app.models import job  # noqa: F401 - registers ORM tables
from app.services.job_runner import run_job
from app.services.queue import JobQueue


logger = logging.getLogger(__name__)


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    Base.metadata.create_all(bind=engine)
    queue = JobQueue()
    logger.info("worker listening on %s", settings.queue_name)
    while True:
        job_id = queue.dequeue(timeout=5)
        if job_id is None:
            continue
        try:
            with SessionLocal() as db:
                run_job(db, job_id)
        except Exception:
            logger.exception("unexpected worker error for job %s", job_id)


if __name__ == "__main__":
    main()

