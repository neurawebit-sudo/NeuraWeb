"""Runs all agent workers as background async tasks within the backend process."""
import asyncio
from app.workers.orchestrator import OrchestratorWorker
from app.workers.research_lead import ResearchLeadWorker
from app.workers.offer_execution import OfferExecutionWorker
from app.workers.ops_watchdog import OpsWatchdogWorker
import structlog

logger = structlog.get_logger()

_tasks: list[asyncio.Task] = []

WORKERS = [
    OrchestratorWorker(),
    ResearchLeadWorker(),
    OfferExecutionWorker(),
    OpsWatchdogWorker(),
]


def start_workers():
    """Start all workers as background tasks."""
    loop = asyncio.get_event_loop()
    for worker in WORKERS:
        task = loop.create_task(worker.run())
        _tasks.append(task)
        logger.info("worker started", agent=worker.agent_name)


def stop_workers():
    """Cancel all worker tasks."""
    for task in _tasks:
        task.cancel()
    _tasks.clear()
    logger.info("all workers stopped")
