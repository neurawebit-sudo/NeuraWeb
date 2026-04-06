from sqlalchemy import Column, String, Boolean, JSON
from app.database import Base
from app.models.base import TimestampMixin, gen_uuid


class Agent(TimestampMixin, Base):
    __tablename__ = "agents"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, unique=True, nullable=False)
    agent_type = Column(String, nullable=False)  # orchestrator, research-lead, offer-execution, ops-watchdog
    status = Column(String, default="idle")  # idle, busy, offline, error
    description = Column(String, default="")
    capabilities = Column(JSON, default=list)
    config = Column(JSON, default=dict)
    is_enabled = Column(Boolean, default=True)
