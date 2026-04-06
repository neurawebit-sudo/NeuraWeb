from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


# === Auth ===
class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    role: str

# === Tasks ===
class TaskCreate(BaseModel):
    title: str
    description: str = ""
    task_type: str = "custom"
    priority: int = Field(default=5, ge=1, le=10)
    assigned_agent_id: Optional[str] = None
    metadata_: dict = Field(default_factory=dict, alias="metadata")
    schedule_cron: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[int] = None
    assigned_agent_id: Optional[str] = None

class TaskOut(BaseModel):
    id: str
    title: str
    description: str
    task_type: str
    status: str
    priority: int
    assigned_agent_id: Optional[str]
    created_by: Optional[str]
    result: Optional[Any]
    error: Optional[str]
    retry_count: int
    max_retries: int
    schedule_cron: Optional[str]
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

# === Agents ===
class AgentOut(BaseModel):
    id: str
    name: str
    agent_type: str
    status: str
    description: str
    capabilities: list
    is_enabled: bool
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class AgentUpdate(BaseModel):
    status: Optional[str] = None
    is_enabled: Optional[bool] = None
    config: Optional[dict] = None

# === Approvals ===
class ApprovalCreate(BaseModel):
    task_id: str
    action_type: str
    action_description: str
    action_payload: dict = Field(default_factory=dict)
    requested_by_agent: Optional[str] = None

class ApprovalDecision(BaseModel):
    status: str  # approved or rejected
    decision_note: str = ""

class ApprovalOut(BaseModel):
    id: str
    task_id: str
    requested_by_agent: Optional[str]
    action_type: str
    action_description: str
    action_payload: dict
    status: str
    decided_by: Optional[str]
    decision_note: Optional[str]
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

# === Leads ===
class LeadCreate(BaseModel):
    name: str
    email: Optional[str] = None
    company: Optional[str] = None
    source: str = "manual"
    notes: str = ""

class LeadUpdate(BaseModel):
    status: Optional[str] = None
    score: Optional[int] = None
    notes: Optional[str] = None

class LeadOut(BaseModel):
    id: str
    name: str
    email: Optional[str]
    company: Optional[str]
    status: str
    source: str
    score: int
    notes: str
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

# === Audit Logs ===
class AuditLogOut(BaseModel):
    id: str
    event_type: str
    actor_type: str
    actor_id: Optional[str]
    resource_type: Optional[str]
    resource_id: Optional[str]
    details: dict
    message: str
    created_at: datetime
    model_config = {"from_attributes": True}

# === Health ===
class HeartbeatIn(BaseModel):
    agent_id: str
    status: str = "healthy"
    cpu_usage: Optional[float] = None
    memory_usage: Optional[float] = None
    details: dict = Field(default_factory=dict)

class SystemHealthOut(BaseModel):
    postgres: str
    redis: str
    agents: list[dict]
    uptime_seconds: float

# === Webhook ===
class WebhookPayload(BaseModel):
    source: str
    event_type: str
    data: dict = Field(default_factory=dict)
