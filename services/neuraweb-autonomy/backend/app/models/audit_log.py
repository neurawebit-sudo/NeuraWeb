from sqlalchemy import Column, String, JSON, Text
from app.database import Base
from app.models.base import TimestampMixin, gen_uuid


class AuditLog(TimestampMixin, Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, default=gen_uuid)
    event_type = Column(String, nullable=False, index=True)  # task.created, task.assigned, approval.requested, etc.
    actor_type = Column(String, nullable=False)  # user, agent, system
    actor_id = Column(String, nullable=True)
    resource_type = Column(String, nullable=True)  # task, agent, approval, lead
    resource_id = Column(String, nullable=True)
    details = Column(JSON, default=dict)
    message = Column(Text, default="")
