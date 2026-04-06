from sqlalchemy import Column, String, JSON, DateTime, Float
from datetime import datetime, timezone
from app.database import Base
from app.models.base import gen_uuid


class AgentHeartbeat(Base):
    __tablename__ = "agent_heartbeats"

    id = Column(String, primary_key=True, default=gen_uuid)
    agent_id = Column(String, nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    status = Column(String, default="healthy")  # healthy, degraded, unhealthy
    cpu_usage = Column(Float, nullable=True)
    memory_usage = Column(Float, nullable=True)
    details = Column(JSON, default=dict)
