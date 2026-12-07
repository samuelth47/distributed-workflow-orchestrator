from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.status import JobStatus
from app.db.session import get_db
from app.models.job import Job
from app.schemas.job import JobAttemptRead, JobCreate, JobRead
from app.services.health import database_is_ready, redis_is_ready
from app.services.metrics import jobs_submitted
from app.services.queue import JobQueue

router = APIRouter()


@router.get("/health/live")
def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready")
def readiness(db: Session = Depends(get_db)) -> dict[str, str]:
    if not database_is_ready(db) or not redis_is_ready(JobQueue()):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="dependencies unavailable")
    return {"status": "ready"}


@router.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@router.post("/jobs", response_model=JobRead, status_code=status.HTTP_201_CREATED)
def create_job(request: JobCreate, db: Session = Depends(get_db)) -> Job:
    job = Job(task_type=request.task_type, payload=request.payload, max_retries=request.max_retries)
    db.add(job)
    db.commit()
    db.refresh(job)
    JobQueue().enqueue(job.id)
    jobs_submitted.inc()
    return job


@router.get("/jobs/{job_id}", response_model=JobRead)
def get_job(job_id: UUID, db: Session = Depends(get_db)) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="job not found")
    return job


@router.get("/jobs", response_model=list[JobRead])
def list_jobs(
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[Job]:
    return list(db.scalars(select(Job).order_by(Job.created_at.desc()).limit(limit)))


@router.get("/jobs/{job_id}/attempts", response_model=list[JobAttemptRead])
def get_attempts(job_id: UUID, db: Session = Depends(get_db)) -> list[JobAttemptRead]:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="job not found")
    return job.attempts


@router.post("/jobs/{job_id}/cancel", response_model=JobRead)
def cancel_job(job_id: UUID, db: Session = Depends(get_db)) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="job not found")
    if job.status in {JobStatus.SUCCEEDED, JobStatus.FAILED}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="finished jobs cannot be cancelled")
    job.status = JobStatus.CANCELLED
    db.commit()
    db.refresh(job)
    return job

