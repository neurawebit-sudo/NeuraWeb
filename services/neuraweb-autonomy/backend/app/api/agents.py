from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.agent import Agent
from app.models.system_health import AgentHeartbeat
from app.models.user import User
from app.schemas import AgentOut, AgentUpdate
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.get("", response_model=list[AgentOut])
async def list_agents(db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    result = await db.execute(select(Agent).order_by(Agent.name))
    return result.scalars().all()


@router.get("/{agent_id}", response_model=AgentOut)
async def get_agent(agent_id: str, db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.patch("/{agent_id}", response_model=AgentOut)
async def update_agent(
    agent_id: str,
    body: AgentUpdate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if body.status is not None:
        agent.status = body.status
    if body.is_enabled is not None:
        agent.is_enabled = body.is_enabled
    if body.config is not None:
        agent.config = body.config
    await db.flush()
    return agent


@router.get("/{agent_id}/heartbeats")
async def agent_heartbeats(
    agent_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AgentHeartbeat)
        .where(AgentHeartbeat.agent_id == agent_id)
        .order_by(AgentHeartbeat.timestamp.desc())
        .limit(50)
    )
    beats = result.scalars().all()
    return [
        {"id": b.id, "status": b.status, "timestamp": b.timestamp.isoformat(),
         "cpu_usage": b.cpu_usage, "memory_usage": b.memory_usage}
        for b in beats
    ]
