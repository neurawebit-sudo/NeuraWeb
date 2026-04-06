from sqlalchemy import Column, String, Integer, JSON, Text, ForeignKey
from app.database import Base
from app.models.base import TimestampMixin, gen_uuid


class Task(TimestampMixin, Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=gen_uuid)
    title = Column(String, nullable=False)
    description = Column(Text, default="")
    task_type = Column(String, nullable=False)  # research, outreach, analysis, ops, custom
    status = Column(String, default="pending")  # pending, assigned, in_progress, awaiting_approval, completed, failed, cancelled
    priority = Column(Integer, default=5)  # 1=highest, 10=lowest
    assigned_agent_id = Column(String, ForeignKey("agents.id"), nullable=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=True)
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    metadata_ = Column("metadata", JSON, default=dict)
    schedule_cron = Column(String, nullable=True)  # cron expression for recurring tasks
    parent_task_id = Column(String, ForeignKey("tasks.id"), nullable=True)
