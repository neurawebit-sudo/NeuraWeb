import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, tasks, agents, approvals, leads, health, webhooks, ws
from app.services.scheduler import start_scheduler, stop_scheduler
from app.services.worker_runner import start_workers, stop_workers

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
)
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("neuraweb-autonomy starting up")
    scheduler = start_scheduler()
    start_workers()
    yield
    stop_workers()
    stop_scheduler(scheduler)
    logger.info("neuraweb-autonomy shutting down")


app = FastAPI(
    title="NeuraWeb Autonomy",
    description="Autonomous AI Operations Platform",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(agents.router)
app.include_router(approvals.router)
app.include_router(leads.router)
app.include_router(health.router)
app.include_router(webhooks.router)
app.include_router(ws.router)


@app.get("/")
async def root():
    return {"service": "neuraweb-autonomy", "status": "running", "docs": "/docs"}
