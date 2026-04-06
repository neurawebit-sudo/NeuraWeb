"""Offer Execution Agent - drafts proposals, manages outreach, handles follow-ups.

ADAPTER STATUS: Uses mock processor. In production, would use Claude API
for drafting and integrate with email/CRM APIs for delivery.
"""
import asyncio
import random
from app.workers.base import BaseWorker
from app.models.task import Task
import structlog

logger = structlog.get_logger()


class OfferExecutionWorker(BaseWorker):
    agent_name = "offer-execution-agent"
    poll_interval = 5

    # Outreach always requires approval
    risky_actions = {"send_email", "outbound_message", "deploy", "delete_data", "external_api_call", "outreach"}

    async def check_needs_approval(self, task, session):
        """Outreach tasks always need approval."""
        meta = task.metadata_ or {}
        action = meta.get("action_type", "")
        if action in self.risky_actions or task.task_type == "outreach":
            return action or "outbound_message"
        return None

    async def process_task(self, task: Task, session) -> dict:
        """
        ADAPTER: Simulates offer/proposal creation. In production, would:
        - Use Claude API to draft personalized proposals
        - Connect to email APIs for sending
        - Update CRM with outreach status
        """
        await asyncio.sleep(random.uniform(1, 2))

        meta = task.metadata_ or {}
        result = {
            "status": "executed",
            "adapter": True,
            "proposal_draft": f"Draft proposal for: {task.title}",
            "template_used": meta.get("template", "standard"),
            "delivery_method": meta.get("delivery", "email"),
            "message": "Offer prepared successfully (adapter mode)",
        }

        logger.info("offer executed", task=task.id, adapter=True)
        return result


if __name__ == "__main__":
    worker = OfferExecutionWorker()
    asyncio.run(worker.run())
