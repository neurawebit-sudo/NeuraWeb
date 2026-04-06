"""Initialize database tables and seed default data."""
import asyncio
from sqlalchemy import select, text
from app.database import engine, async_session, Base
from app.models import *  # noqa - import all models to register them
from app.models.user import User
from app.models.agent import Agent
from app.middleware.auth import hash_password
from app.config import get_settings
import structlog

logger = structlog.get_logger()

SEED_AGENTS = [
    {
        "name": "orchestrator-agent",
        "agent_type": "orchestrator",
        "description": "Central orchestrator that coordinates task distribution and monitors overall system flow.",
        "capabilities": ["task_routing", "agent_coordination", "scheduling"],
    },
    {
        "name": "research-lead-agent",
        "agent_type": "research-lead",
        "description": "Researches and qualifies leads, enriches contact data, scores prospects.",
        "capabilities": ["web_research", "data_enrichment", "lead_scoring"],
    },
    {
        "name": "offer-execution-agent",
        "agent_type": "offer-execution",
        "description": "Prepares and executes outbound offers, drafts proposals, manages follow-ups.",
        "capabilities": ["proposal_drafting", "outreach", "follow_up"],
    },
    {
        "name": "ops-watchdog-agent",
        "agent_type": "ops-watchdog",
        "description": "Monitors system health, detects anomalies, triggers alerts, manages retries.",
        "capabilities": ["monitoring", "alerting", "auto_retry", "health_check"],
    },
]


async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("database tables created")

    settings = get_settings()
    async with async_session() as session:
        # Create admin user if not exists
        result = await session.execute(select(User).where(User.email == settings.admin_email))
        if not result.scalar_one_or_none():
            admin = User(
                email=settings.admin_email,
                hashed_password=hash_password(settings.admin_password),
                full_name="Admin",
                role="admin",
            )
            session.add(admin)
            logger.info("admin user created", email=settings.admin_email)

        # Seed agents
        for agent_data in SEED_AGENTS:
            result = await session.execute(select(Agent).where(Agent.name == agent_data["name"]))
            if not result.scalar_one_or_none():
                agent = Agent(**agent_data)
                session.add(agent)
                logger.info("agent seeded", name=agent_data["name"])

        await session.commit()
    logger.info("database initialization complete")


if __name__ == "__main__":
    asyncio.run(init())
