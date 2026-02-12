from __future__ import annotations

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

from neuraweb_shared.schemas import Health

SERVICE_NAME = "NeuraCore"
SERVICE_PORT = int(os.getenv("PORT", "8000"))

app = FastAPI(
    title=f"NeuraCore API",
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

import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from neuraweb_shared.utils import new_id

router = APIRouter(prefix="/v1", tags=["gateway"])

LEAD_ENGINE_URL = os.getenv("LEAD_ENGINE_URL", "http://localhost:8001")
AUTOMATION_HUB_URL = os.getenv("AUTOMATION_HUB_URL", "http://localhost:8002")
ANALYTICS_URL = os.getenv("ANALYTICS_URL", "http://localhost:8003")


class ProxyRequest(BaseModel):
    path: str
    method: str = "GET"
    json: dict | None = None


@router.post("/proxy")
async def proxy(req: ProxyRequest):
    """Minimal proxy endpoint for early testing. Replace with proper routing/auth."""
    url_map = {
        "lead": LEAD_ENGINE_URL,
        "automation": AUTOMATION_HUB_URL,
        "analytics": ANALYTICS_URL,
    }
    # Expected: /lead/..., /automation/..., /analytics/...
    parts = req.path.strip("/").split("/", 1)
    if not parts or parts[0] not in url_map:
        raise HTTPException(status_code=400, detail="Invalid path. Use /lead/*, /automation/*, /analytics/*")

    base = url_map[parts[0]]
    suffix = "/" + parts[1] if len(parts) > 1 else ""
    url = base + suffix

    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.request(req.method.upper(), url, json=req.json)
        try:
            payload = r.json()
        except Exception:
            payload = {"raw": r.text}
    return {
        "request_id": new_id("req"),
        "upstream_status": r.status_code,
        "upstream": url,
        "data": payload,
    }

app.include_router(router)
