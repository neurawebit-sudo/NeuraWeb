from sqlalchemy import Column, String, Boolean
from app.database import Base
from app.models.base import TimestampMixin, gen_uuid


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, default="")
    is_active = Column(Boolean, default=True)
    role = Column(String, default="viewer")  # admin, operator, viewer
