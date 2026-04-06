"""Task scheduler using APScheduler for recurring tasks."""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select
from app.database import async_session
from app.models.task import Task
from app.models.audit_log import AuditLog
import structlog

logger = structlog.get_logger()

_scheduler: AsyncIOScheduler | None = None


async def run_scheduled_tasks():
    """Check for recurring tasks and create new instances."""
    async with async_session() as session:
        result = await session.execute(
            select(Task).where(
                Task.schedule_cron.isnot(None),
                Task.status.in_(["completed", "failed"]),
            )
        )
        recurring = result.scalars().all()
        for task in recurring:
            new_task = Task(
                title=task.title,
                description=task.description,
                task_type=task.task_type,
                priority=task.priority,
                assigned_agent_id=task.assigned_agent_id,
                created_by=task.created_by,
                metadata_=task.metadata_,
                schedule_cron=task.schedule_cron,
                parent_task_id=task.id,
                status="assigned" if task.assigned_agent_id else "pending",
            )
            session.add(new_task)
            log = AuditLog(
                event_type="task.scheduled",
                actor_type="system",
                resource_type="task",
                resource_id=new_task.id,
                message=f"Scheduled task created: {task.title}",
            )
            session.add(log)
            logger.info("scheduled task created", title=task.title)
        await session.commit()


async def check_agent_health():
    """Periodic health check - mark agents without recent heartbeats as offline."""
    from datetime import datetime, timezone, timedelta
    from app.models.agent import Agent
    from app.models.system_health import AgentHeartbeat

    async with async_session() as session:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=5)
        agents_result = await session.execute(select(Agent).where(Agent.is_enabled == True))
        for agent in agents_result.scalars().all():
            hb_result = await session.execute(
                select(AgentHeartbeat)
                .where(AgentHeartbeat.agent_id == agent.id)
                .order_by(AgentHeartbeat.timestamp.desc())
                .limit(1)
            )
            hb = hb_result.scalar_one_or_none()
            if hb and hb.timestamp < cutoff and agent.status != "offline":
                agent.status = "offline"
                logger.warning("agent marked offline", agent=agent.name)
        await session.commit()


def start_scheduler() -> AsyncIOScheduler:
    global _scheduler
    _scheduler = AsyncIOScheduler()
    _scheduler.add_job(run_scheduled_tasks, "interval", minutes=1, id="scheduled_tasks")
    _scheduler.add_job(check_agent_health, "interval", seconds=30, id="health_check")
    _scheduler.start()
    logger.info("scheduler started")
    return _scheduler


def stop_scheduler(scheduler: AsyncIOScheduler | None = None):
    s = scheduler or _scheduler
    if s:
        s.shutdown(wait=False)
        logger.info("scheduler stopped")
