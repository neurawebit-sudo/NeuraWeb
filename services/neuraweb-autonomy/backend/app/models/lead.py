from sqlalchemy import Column, String, JSON, Text, Integer
from app.database import Base
from app.models.base import TimestampMixin, gen_uuid


class Lead(TimestampMixin, Base):
    __tablename__ = "leads"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    company = Column(String, nullable=True)
    status = Column(String, default="new")  # new, contacted, qualified, proposal, won, lost
    source = Column(String, default="manual")  # manual, web, referral, agent
    score = Column(Integer, default=0)
    notes = Column(Text, default="")
    metadata_ = Column("metadata", JSON, default=dict)
