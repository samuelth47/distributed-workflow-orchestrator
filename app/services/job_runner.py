import logging
import time
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.status import JobStatus
from app.models.job import Job, JobAttempt
from app.services.metrics import job_attempts, job_duration, jobs_completed
from app.services.retry import retry_delay, should_retry
from app.services.tasks import execute_task

logger = logging.getLogger(__name__)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def run_job(db: Session, job_id: UUID) -> None:
    job = db.get(Job, job_id)
    if job is None:
        logger.warning("Job %s was removed before execution", job_id)
        return
    if job.status in {JobStatus.CANCELLED, JobStatus.SUCCEEDED}:
        return

    job.status = JobStatus.RUNNING
    job.started_at = job.started_at or utcnow()
    job.attempt_count += 1
    attempt_number = job.attempt_count
    attempt = JobAttempt(job_id=job.id, attempt_number=attempt_number, status=JobStatus.RUNNING)
    db.add(attempt)
    db.commit()

    started = time.perf_counter()
    try:
        result = execute_task(job.task_type, job.payload, attempt_number)
    except Exception as exc:
        message = str(exc)
        attempt.status = JobStatus.FAILED
        attempt.error_message = message
        attempt.finished_at = utcnow()
        job.error_message = message
        job_duration.observe(time.perf_counter() - started)
        job_attempts.labels(status=JobStatus.FAILED).inc()
        if should_retry(attempt_number, job.max_retries):
            job.status = JobStatus.QUEUED
            db.commit()
            delay = retry_delay(attempt_number, get_settings().retry_base_seconds)
            logger.info("Job %s retry %s scheduled after %ss", job.id, attempt_number, delay)
            time.sleep(delay)
            from app.services.queue import JobQueue

            JobQueue().enqueue(job.id)
        else:
            job.status = JobStatus.FAILED
            job.finished_at = utcnow()
            db.commit()
            jobs_completed.labels(status=JobStatus.FAILED).inc()
        return

    attempt.status = JobStatus.SUCCEEDED
    attempt.finished_at = utcnow()
    job.status = JobStatus.SUCCEEDED
    job.result = result
    job.error_message = None
    job.finished_at = utcnow()
    db.commit()
    job_duration.observe(time.perf_counter() - started)
    job_attempts.labels(status=JobStatus.SUCCEEDED).inc()
    jobs_completed.labels(status=JobStatus.SUCCEEDED).inc()

