import time
from fastapi import APIRouter, Depends
from sqlalchemy import text, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db, engine
from app.models.agent import Agent
from app.models.system_health import AgentHeartbeat
from app.models.audit_log import AuditLog
from app.schemas import HeartbeatIn, SystemHealthOut, AuditLogOut
from app.middleware.auth import get_current_user
from app.models.user import User
import redis.asyncio as aioredis
from app.config import get_settings

router = APIRouter(prefix="/api", tags=["health"])
_start_time = time.time()


@router.get("/health", response_model=SystemHealthOut)
async def system_health(db: AsyncSession = Depends(get_db)):
    # Postgres check
    pg_status = "healthy"
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        pg_status = "unhealthy"

    # Redis check
    redis_status = "healthy"
    try:
        settings = get_settings()
        r = aioredis.from_url(settings.redis_url)
        await r.ping()
        await r.aclose()
    except Exception:
        redis_status = "unhealthy"

    # Agent status with latest heartbeats
    agents_result = await db.execute(select(Agent))
    agents = agents_result.scalars().all()
    agent_info = []
    for a in agents:
        hb_result = await db.execute(
            select(AgentHeartbeat)
            .where(AgentHeartbeat.agent_id == a.id)
            .order_by(AgentHeartbeat.timestamp.desc())
            .limit(1)
        )
        hb = hb_result.scalar_one_or_none()
        agent_info.append({
            "id": a.id,
            "name": a.name,
            "status": a.status,
            "is_enabled": a.is_enabled,
            "last_heartbeat": hb.timestamp.isoformat() if hb else None,
        })

    return SystemHealthOut(
        postgres=pg_status,
        redis=redis_status,
        agents=agent_info,
        uptime_seconds=round(time.time() - _start_time, 1),
    )


@router.post("/heartbeat")
async def record_heartbeat(body: HeartbeatIn, db: AsyncSession = Depends(get_db)):
    hb = AgentHeartbeat(
        agent_id=body.agent_id,
        status=body.status,
        cpu_usage=body.cpu_usage,
        memory_usage=body.memory_usage,
        details=body.details,
    )
    db.add(hb)
    # Update agent status
    agent_result = await db.execute(select(Agent).where(Agent.id == body.agent_id))
    agent = agent_result.scalar_one_or_none()
    if agent:
        agent.status = "idle" if body.status == "healthy" else body.status
    await db.flush()
    return {"status": "ok"}


@router.get("/logs", response_model=list[AuditLogOut])
async def get_logs(
    limit: int = 100,
    event_type: str | None = None,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    q = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
    if event_type:
        q = q.where(AuditLog.event_type == event_type)
    result = await db.execute(q)
    return result.scalars().all()
