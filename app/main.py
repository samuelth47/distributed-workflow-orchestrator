from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import Base, engine
from app.models import job  # noqa: F401 - registers ORM tables before create_all


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Distributed Workflow Orchestrator",
    description="A small production-style job platform with durable state, retries, and workers.",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(router)

