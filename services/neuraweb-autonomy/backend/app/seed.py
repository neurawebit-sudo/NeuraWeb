"""Seed demo data for development."""
import asyncio
from sqlalchemy import select
from app.database import async_session
from app.models.agent import Agent
from app.models.task import Task
from app.models.lead import Lead
from app.models.user import User
from app.models.audit_log import AuditLog
import structlog

logger = structlog.get_logger()


async def seed():
    async with async_session() as session:
        # Get admin user
        result = await session.execute(select(User).where(User.role == "admin").limit(1))
        admin = result.scalar_one_or_none()
        if not admin:
            logger.error("No admin user found. Run init_db first.")
            return

        # Get agents
        agents_result = await session.execute(select(Agent))
        agents = {a.name: a for a in agents_result.scalars().all()}

        orchestrator = agents.get("orchestrator-agent")
        research = agents.get("research-lead-agent")
        offer = agents.get("offer-execution-agent")

        # Seed leads
        leads_data = [
            {"name": "Alice Johnson", "email": "alice@techcorp.io", "company": "TechCorp", "status": "new", "source": "web", "score": 72},
            {"name": "Bob Smith", "email": "bob@startupxyz.com", "company": "StartupXYZ", "status": "contacted", "source": "referral", "score": 85},
            {"name": "Carol Davis", "email": "carol@bigco.com", "company": "BigCo", "status": "qualified", "source": "agent", "score": 91},
            {"name": "Dave Wilson", "email": "dave@smallbiz.net", "company": "SmallBiz", "status": "new", "source": "web", "score": 45},
            {"name": "Eve Martinez", "email": "eve@enterprise.co", "company": "Enterprise Ltd", "status": "proposal", "source": "referral", "score": 88},
        ]
        for ld in leads_data:
            existing = await session.execute(select(Lead).where(Lead.email == ld["email"]))
            if not existing.scalar_one_or_none():
                session.add(Lead(**ld))

        # Seed tasks
        tasks_data = [
            {"title": "Research TechCorp as potential client", "task_type": "research", "priority": 3,
             "assigned_agent_id": research.id if research else None, "status": "assigned",
             "metadata_": {"lead_name": "Alice Johnson", "company": "TechCorp"}},
            {"title": "Draft proposal for BigCo", "task_type": "outreach", "priority": 2,
             "assigned_agent_id": offer.id if offer else None, "status": "assigned",
             "metadata_": {"lead_name": "Carol Davis", "company": "BigCo", "action_type": "outbound_message"}},
            {"title": "System health audit", "task_type": "ops", "priority": 5,
             "status": "pending"},
            {"title": "Enrich lead data for Q2 prospects", "task_type": "research", "priority": 4,
             "status": "pending"},
            {"title": "Follow up with StartupXYZ", "task_type": "outreach", "priority": 3,
             "status": "pending", "metadata_": {"lead_name": "Bob Smith", "company": "StartupXYZ"}},
        ]
        for td in tasks_data:
            td["created_by"] = admin.id
            existing = await session.execute(select(Task).where(Task.title == td["title"]))
            if not existing.scalar_one_or_none():
                session.add(Task(**td))

        await session.commit()
        logger.info("seed data created")


if __name__ == "__main__":
    asyncio.run(seed())
