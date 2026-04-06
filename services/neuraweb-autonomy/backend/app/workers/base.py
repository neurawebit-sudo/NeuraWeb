"""Base agent worker with heartbeat, retry logic, and task processing loop."""
import asyncio
import random
from datetime import datetime, timezone
from sqlalchemy import select
from app.database import async_session
from app.models.agent import Agent
from app.models.task import Task
from app.models.audit_log import AuditLog
from app.models.system_health import AgentHeartbeat
from app.models.approval import Approval
from app.services.events import broadcast
import structlog

logger = structlog.get_logger()


class BaseWorker:
    """Base class for all agent workers."""

    agent_name: str = "base-agent"
    poll_interval: int = 5  # seconds

    # Actions that require approval before execution
    risky_actions = {"send_email", "delete_data", "outbound_message", "deploy", "external_api_call"}

    async def get_agent(self, session) -> Agent | None:
        result = await session.execute(select(Agent).where(Agent.name == self.agent_name))
        return result.scalar_one_or_none()

    async def send_heartbeat(self):
        async with async_session() as session:
            agent = await self.get_agent(session)
            if not agent:
                return
            hb = AgentHeartbeat(
                agent_id=agent.id,
                status="healthy",
                details={"worker": self.agent_name},
            )
            session.add(hb)
            await session.commit()

    async def process_task(self, task: Task, session) -> dict:
        """Override in subclasses. Return result dict. Raise exception on failure."""
        return {"status": "processed", "message": f"Task {task.id} processed by {self.agent_name}"}

    async def check_needs_approval(self, task: Task, session) -> str | None:
        """Check if task needs approval. Return action_type if yes, None if no."""
        task_meta = task.metadata_ or {}
        action = task_meta.get("action_type", "")
        if action in self.risky_actions:
            return action
        return None

    async def request_approval(self, task: Task, action_type: str, session):
        approval = Approval(
            task_id=task.id,
            requested_by_agent=task.assigned_agent_id,
            action_type=action_type,
            action_description=f"Agent {self.agent_name} requests approval for: {action_type} on task '{task.title}'",
            action_payload=task.metadata_ or {},
        )
        session.add(approval)
        task.status = "awaiting_approval"

        log = AuditLog(
            event_type="approval.requested",
            actor_type="agent",
            actor_id=task.assigned_agent_id,
            resource_type="task",
            resource_id=task.id,
            message=f"Approval requested for {action_type}",
        )
        session.add(log)
        await session.flush()

        await broadcast({
            "type": "approval.requested",
            "task_id": task.id,
            "action_type": action_type,
            "agent": self.agent_name,
        })

    async def run_once(self):
        """Pick up one assigned task and process it."""
        async with async_session() as session:
            agent = await self.get_agent(session)
            if not agent or not agent.is_enabled:
                return

            # Find next task assigned to this agent
            result = await session.execute(
                select(Task)
                .where(Task.assigned_agent_id == agent.id, Task.status == "assigned")
                .order_by(Task.priority, Task.created_at)
                .limit(1)
            )
            task = result.scalar_one_or_none()
            if not task:
                return

            # Transition to in_progress
            task.status = "in_progress"
            agent.status = "busy"
            log = AuditLog(
                event_type="task.started",
                actor_type="agent",
                actor_id=agent.id,
                resource_type="task",
                resource_id=task.id,
                message=f"Agent {self.agent_name} started processing '{task.title}'",
            )
            session.add(log)
            await session.commit()

            await broadcast({"type": "task.started", "task_id": task.id, "agent": self.agent_name})

            # Check if approval is needed
            action_type = await self.check_needs_approval(task, session)
            if action_type:
                await self.request_approval(task, action_type, session)
                agent.status = "idle"
                await session.commit()
                logger.info("approval requested", task=task.id, action=action_type)
                return

            # Process
            try:
                result_data = await self.process_task(task, session)
                task.status = "completed"
                task.result = result_data
                log = AuditLog(
                    event_type="task.completed",
                    actor_type="agent",
                    actor_id=agent.id,
                    resource_type="task",
                    resource_id=task.id,
                    message=f"Task '{task.title}' completed by {self.agent_name}",
                    details=result_data,
                )
                session.add(log)
                await broadcast({"type": "task.completed", "task_id": task.id, "agent": self.agent_name})
                logger.info("task completed", task=task.id, agent=self.agent_name)
            except Exception as e:
                task.status = "failed"
                task.error = str(e)
                log = AuditLog(
                    event_type="task.failed",
                    actor_type="agent",
                    actor_id=agent.id,
                    resource_type="task",
                    resource_id=task.id,
                    message=f"Task '{task.title}' failed: {e}",
                )
                session.add(log)
                await broadcast({"type": "task.failed", "task_id": task.id, "error": str(e)})
                logger.error("task failed", task=task.id, error=str(e))

            agent.status = "idle"
            await session.commit()

    async def run(self):
        """Main loop: heartbeat + process tasks."""
        logger.info("worker starting", agent=self.agent_name)
        heartbeat_counter = 0
        while True:
            try:
                if heartbeat_counter % 6 == 0:  # heartbeat every ~30s
                    await self.send_heartbeat()
                await self.run_once()
                heartbeat_counter += 1
            except Exception as e:
                logger.error("worker error", agent=self.agent_name, error=str(e))
            await asyncio.sleep(self.poll_interval)
