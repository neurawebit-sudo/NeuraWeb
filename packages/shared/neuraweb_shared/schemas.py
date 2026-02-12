from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


class Health(BaseModel):
    status: Literal["ok"] = "ok"
    service: str
    ts: datetime = Field(default_factory=datetime.utcnow)


class Event(BaseModel):
    event_id: str
    type: str
    ts: datetime = Field(default_factory=datetime.utcnow)
    actor: Optional[str] = None
    payload: dict[str, Any] = Field(default_factory=dict)


class Lead(BaseModel):
    lead_id: str
    name: str
    email: str | None = None
    phone: str | None = None
    source: str = "unknown"
    status: Literal["new", "qualified", "disqualified"] = "new"
    score: int = 0
    notes: list[str] = Field(default_factory=list)
