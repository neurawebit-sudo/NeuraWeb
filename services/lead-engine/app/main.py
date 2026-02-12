from __future__ import annotations

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

from neuraweb_shared.schemas import Health

SERVICE_NAME = "Lead Engine"
SERVICE_PORT = int(os.getenv("PORT", "8001"))

app = FastAPI(
    title=f"Lead Engine API",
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
from pydantic import BaseModel, EmailStr
from neuraweb_shared.schemas import Lead, Event
from neuraweb_shared.utils import new_id

router = APIRouter(prefix="/v1", tags=["leads"])

# In-memory storage (MVP). Replace with Postgres.
LEADS: dict[str, Lead] = {}

class LeadCreate(BaseModel):
    name: str
    email: EmailStr | None = None
    phone: str | None = None
    source: str = "web"

class QualificationAnswer(BaseModel):
    lead_id: str
    budget: int | None = None
    goal: str | None = None
    timeline_days: int | None = None

@router.post("/leads", response_model=Lead)
def create_lead(body: LeadCreate):
    lead_id = new_id("lead")
    lead = Lead(
        lead_id=lead_id,
        name=body.name,
        email=str(body.email) if body.email else None,
        phone=body.phone,
        source=body.source,
        status="new",
        score=0,
    )
    LEADS[lead_id] = lead
    return lead

@router.get("/leads/{lead_id}", response_model=Lead)
def get_lead(lead_id: str):
    return LEADS[lead_id]

@router.post("/qualify", response_model=Event)
def qualify(body: QualificationAnswer):
    lead = LEADS[body.lead_id]
    score = 0
    if body.budget is not None:
        score += min(body.budget // 100, 50)  # crude scoring
    if body.timeline_days is not None and body.timeline_days <= 14:
        score += 20
    if body.goal:
        score += 10

    lead.score = score
    lead.status = "qualified" if score >= 30 else "new"
    lead.notes.append(f"goal={body.goal} budget={body.budget} timeline_days={body.timeline_days}")

    ev = Event(
        event_id=new_id("ev"),
        type="lead_qualified" if lead.status == "qualified" else "lead_updated",
        actor="lead-engine",
        payload=lead.model_dump(),
    )
    return ev

app.include_router(router)
