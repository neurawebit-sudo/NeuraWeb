from __future__ import annotations

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

from neuraweb_shared.schemas import Health

SERVICE_NAME = "Analytics"
SERVICE_PORT = int(os.getenv("PORT", "8003"))

app = FastAPI(
    title=f"Analytics API",
    version="0.1.0",
    description="NeuraWeb MVP service boilerplate.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", response_model=Health)
def health():
    return Health(service=SERVICE_NAME)

@app.get("/")
def root():
    return {
        "service": SERVICE_NAME,
        "message": "MVP foundation running.",
        "docs": "/docs",
    }

from fastapi import APIRouter
from pydantic import BaseModel
from neuraweb_shared.schemas import Event
from neuraweb_shared.utils import new_id

router = APIRouter(prefix="/v1", tags=["analytics"])

EVENTS: list[Event] = []

class EventIn(BaseModel):
    type: str
    actor: str | None = None
    payload: dict = {}

@router.post("/events", response_model=Event)
def ingest(body: EventIn):
    ev = Event(event_id=new_id("ev"), type=body.type, actor=body.actor, payload=body.payload)
    EVENTS.append(ev)
    return ev

@router.get("/events")
def list_events(limit: int = 50):
    return [e.model_dump() for e in EVENTS[-limit:]]

@router.get("/counts")
def counts():
    out: dict[str, int] = {}
    for e in EVENTS:
        out[e.type] = out.get(e.type, 0) + 1
    return out

app.include_router(router)
