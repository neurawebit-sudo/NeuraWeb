"""Ops Watchdog Agent - monitors health, retries failed tasks, triggers alerts.

This agent is mostly REAL logic (monitoring, retry) with ADAPTER alert delivery.
"""
import asyncio
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, func
from app.database import async_session
from app.models.task import Task
from app.models.agent import Agent
from app.models.audit_log import AuditLog
from app.models.system_health import AgentHeartbeat
from app.workers.base import BaseWorker
from app.services.events import broadcast
import structlog

logger = structlog.get_logger()


class OpsWatchdogWorker(BaseWorker):
    agent_name = "ops-watchdog-agent"
    poll_interval = 10

    async def process_task(self, task, session) -> dict:
        """Process ops/monitoring tasks."""
        return {"status": "monitored", "message": f"Ops check completed for: {task.title}"}

    async def auto_retry_failed_tasks(self):
        """REAL: Automatically retry failed tasks that haven't exceeded max retries."""
        async with async_session() as session:
            result = await session.execute(
                select(Task).where(
                    Task.status == "failed",
                    Task.retry_count < Task.max_retries,
                )
            )
            failed_tasks = result.scalars().all()

            for task in failed_tasks:
                task.status = "pending"
                task.retry_count += 1
                task.error = None

                log = AuditLog(
                    event_type="task.auto_retried",
                    actor_type="agent",
                    resource_type="task",
                    resource_id=task.id,
                    message=f"Watchdog auto-retried '{task.title}' (attempt {task.retry_count})",
                )
                session.add(log)
                await broadcast({"type": "task.retried", "task_id": task.id, "auto": True})
                logger.info("auto-retry", task=task.id, attempt=task.retry_count)

            await session.commit()

    async def check_stale_tasks(self):
        """REAL: Flag tasks stuck in_progress for too long."""
        async with async_session() as session:
            cutoff = datetime.now(timezone.utc) - timedelta(minutes=30)
            result = await session.execute(
                select(Task).where(
                    Task.status == "in_progress",
                    Task.updated_at < cutoff,
                )
            )
            stale = result.scalars().all()
            for task in stale:
                log = AuditLog(
                    event_type="task.stale_warning",
                    actor_type="agent",
                    resource_type="task",
                    resource_id=task.id,
                    message=f"WARNING: Task '{task.title}' has been in_progress for >30min",
                )
                session.add(log)
                await broadcast({"type": "task.stale", "task_id": task.id})
                logger.warning("stale task detected", task=task.id)
            await session.commit()

    async def run_once(self):
        """Extended run: normal processing + watchdog duties."""
        await self.auto_retry_failed_tasks()
        await self.check_stale_tasks()
        await super().run_once()


if __name__ == "__main__":
    worker = OpsWatchdogWorker()
    asyncio.run(worker.run())
