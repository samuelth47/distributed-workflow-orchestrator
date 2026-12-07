# Distributed Workflow Orchestrator

A small production-style job processing platform. Clients submit jobs through a FastAPI API; PostgreSQL stores durable job state and attempt history; Redis provides the work queue; one or more worker processes execute jobs and retry failures. Prometheus and Grafana provide a starting point for monitoring.

## What it demonstrates

- API-to-worker handoff through a durable database record plus Redis queue
- Explicit job lifecycle: `queued -> running -> succeeded|failed|cancelled`
- Retry policy with exponential backoff and per-attempt history
- Health checks, structured logs, Prometheus metrics, and a Grafana dashboard
- Docker Compose for a reproducible local environment
- Unit tests around retry behavior, task execution, and request validation

## Run locally

Requirements: Docker Desktop with Compose.

```powershell
docker compose up --build
```

Open:

- API docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (default local login is `admin` / `admin`)

Submit a job:

```powershell
$body = '{"task_type":"echo","payload":{"message":"hello"}}'
$job = Invoke-RestMethod -Method Post -Uri http://localhost:8000/jobs -ContentType 'application/json' -Body $body
$job.id
Invoke-RestMethod http://localhost:8000/jobs/$($job.id)
```

Try retry behavior:

```powershell
$body = '{"task_type":"flaky","payload":{"failures_before_success":2},"max_retries":3}'
Invoke-RestMethod -Method Post -Uri http://localhost:8000/jobs -ContentType 'application/json' -Body $body
```

The included worker handles `echo`, `sleep`, `flaky`, and `fail` task types. The task registry is deliberately small so it is easy to replace with real business jobs later.

## Run tests without Docker

Create a virtual environment, install the dependencies, and run:

```powershell
python -m venv .venv
\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

The unit tests do not require PostgreSQL or Redis. The full API/worker path is exercised with Compose.

## Architecture

```text
client -> FastAPI -> PostgreSQL (job state)
              \-> Redis list (job id)
                      |
                  worker(s) -> task handler -> PostgreSQL attempt/result
                                      |
                                Prometheus -> Grafana
```

## Strong resume bullets

- Built a distributed workflow orchestrator with FastAPI, PostgreSQL, Redis, and Docker Compose, supporting asynchronous job execution, durable status history, cancellation, and retries with exponential backoff.
- Instrumented the platform with Prometheus metrics, health checks, structured logging, and a Grafana dashboard for job throughput, failures, attempts, and latency.
- Added automated tests for retry policy, task execution, and request validation, with a local reproducible development environment.

## Next upgrades

1. Add authentication and per-user job ownership.
2. Replace Redis list dispatch with Redis Streams or Kafka for stronger delivery semantics.
3. Add idempotency keys and a dead-letter queue.
4. Add Alembic migrations and integration tests that start real dependencies.
5. Deploy to Kubernetes with Helm and autoscaling workers.

