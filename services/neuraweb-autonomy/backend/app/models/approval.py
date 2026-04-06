from sqlalchemy import Column, String, JSON, Text, ForeignKey
from app.database import Base
from app.models.base import TimestampMixin, gen_uuid


class Approval(TimestampMixin, Base):
    __tablename__ = "approvals"

    id = Column(String, primary_key=True, default=gen_uuid)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    requested_by_agent = Column(String, ForeignKey("agents.id"), nullable=True)
    action_type = Column(String, nullable=False)  # send_email, delete_data, outbound_message, deploy, custom
    action_description = Column(Text, nullable=False)
    action_payload = Column(JSON, default=dict)
    status = Column(String, default="pending")  # pending, approved, rejected
    decided_by = Column(String, ForeignKey("users.id"), nullable=True)
    decision_note = Column(Text, nullable=True)
