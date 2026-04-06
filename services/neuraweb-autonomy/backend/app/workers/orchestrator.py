"""Orchestrator agent - coordinates task distribution across agents."""
import asyncio
from sqlalchemy import select
from app.database import async_session
from app.models.agent import Agent
from app.models.task import Task
from app.models.audit_log import AuditLog
from app.workers.base import BaseWorker
from app.services.events import broadcast
import structlog

logger = structlog.get_logger()

# Mapping of task types to preferred agent types
ROUTING_TABLE = {
    "research": "research-lead",
    "outreach": "offer-execution",
    "analysis": "research-lead",
    "ops": "ops-watchdog",
    "monitoring": "ops-watchdog",
    "proposal": "offer-execution",
}


class OrchestratorWorker(BaseWorker):
    agent_name = "orchestrator-agent"
    poll_interval = 3

    async def process_task(self, task, session) -> dict:
        return {"status": "orchestrated", "message": "Task processed by orchestrator"}

    async def run_once(self):
        """Orchestrator's main job: route unassigned tasks to appropriate agents."""
        async with async_session() as session:
            agent = await self.get_agent(session)
            if not agent or not agent.is_enabled:
                return

            # Find unassigned pending tasks
            result = await session.execute(
                select(Task)
                .where(Task.status == "pending", Task.assigned_agent_id.is_(None))
                .order_by(Task.priority, Task.created_at)
                .limit(5)
            )
            pending_tasks = result.scalars().all()

            for task in pending_tasks:
                # Determine target agent type
                target_type = ROUTING_TABLE.get(task.task_type)
                if not target_type:
                    # Default to self for custom tasks
                    target_type = "orchestrator"

                # Find available agent of that type
                agent_result = await session.execute(
                    select(Agent).where(
                        Agent.agent_type == target_type,
                        Agent.is_enabled == True,
                        Agent.status.in_(["idle", "busy"]),  # not offline/error
                    ).limit(1)
                )
                target_agent = agent_result.scalar_one_or_none()

                if target_agent:
                    task.assigned_agent_id = target_agent.id
                    task.status = "assigned"

                    log = AuditLog(
                        event_type="task.assigned",
                        actor_type="agent",
                        actor_id=agent.id,
                        resource_type="task",
                        resource_id=task.id,
                        message=f"Orchestrator assigned '{task.title}' to {target_agent.name}",
                    )
                    session.add(log)

                    await broadcast({
                        "type": "task.assigned",
                        "task_id": task.id,
                        "agent": target_agent.name,
                    })
                    logger.info("task routed", task=task.id, agent=target_agent.name)

            await session.commit()

        # Also do normal worker processing (for tasks assigned directly to orchestrator)
        await super().run_once()


if __name__ == "__main__":
    worker = OrchestratorWorker()
    asyncio.run(worker.run())
