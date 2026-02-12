from __future__ import annotations

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

from neuraweb_shared.schemas import Health

SERVICE_NAME = "Automation Hub"
SERVICE_PORT = int(os.getenv("PORT", "8002"))

app = FastAPI(
    title=f"Automation Hub API",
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
from pydantic import BaseModel, Field
from neuraweb_shared.utils import new_id
from neuraweb_shared.schemas import Event

router = APIRouter(prefix="/v1", tags=["workflows"])

# In-memory workflows (MVP). Replace with DB.
WORKFLOWS: dict[str, dict] = {}

class WorkflowCreate(BaseModel):
    name: str
    trigger: str = Field(description="e.g. lead_qualified")
    actions: list[dict] = Field(default_factory=list, description="List of action dicts (webhook/email/etc)")

class WorkflowRun(BaseModel):
    workflow_id: str
    event: dict

@router.post("/workflows")
def create_workflow(body: WorkflowCreate):
    wf_id = new_id("wf")
    WORKFLOWS[wf_id] = body.model_dump() | {"workflow_id": wf_id}
    return WORKFLOWS[wf_id]

@router.get("/workflows/{workflow_id}")
def get_workflow(workflow_id: str):
    return WORKFLOWS[workflow_id]

@router.post("/run", response_model=Event)
def run_workflow(body: WorkflowRun):
    wf = WORKFLOWS[body.workflow_id]
    # MVP: just return an event showing what would be executed.
    return Event(
        event_id=new_id("ev"),
        type="workflow_executed_stub",
        actor="automation-hub",
        payload={
            "workflow": wf,
            "input_event": body.event,
            "result": {"status": "stub", "executed_actions": wf.get("actions", [])},
        },
    )

app.include_router(router)
