from prometheus_client import Counter, Histogram


jobs_submitted = Counter("orchestrator_jobs_submitted_total", "Jobs submitted to the API")
jobs_completed = Counter("orchestrator_jobs_completed_total", "Jobs completed", ["status"])
job_attempts = Counter("orchestrator_job_attempts_total", "Worker attempts", ["status"])
job_duration = Histogram("orchestrator_job_duration_seconds", "Job execution time")

