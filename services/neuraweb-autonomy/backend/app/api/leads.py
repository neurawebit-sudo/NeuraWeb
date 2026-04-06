from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.lead import Lead
from app.models.user import User
from app.schemas import LeadCreate, LeadUpdate, LeadOut
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/api/leads", tags=["leads"])


@router.get("", response_model=list[LeadOut])
async def list_leads(
    status: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    q = select(Lead).order_by(Lead.created_at.desc()).offset(offset).limit(limit)
    if status:
        q = q.where(Lead.status == status)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/stats")
async def lead_stats(db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    result = await db.execute(select(Lead.status, func.count(Lead.id)).group_by(Lead.status))
    return {row[0]: row[1] for row in result.all()}


@router.post("", response_model=LeadOut, status_code=201)
async def create_lead(body: LeadCreate, db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    lead = Lead(name=body.name, email=body.email, company=body.company, source=body.source, notes=body.notes)
    db.add(lead)
    await db.flush()
    return lead


@router.patch("/{lead_id}", response_model=LeadOut)
async def update_lead(
    lead_id: str,
    body: LeadUpdate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    if body.status is not None:
        lead.status = body.status
    if body.score is not None:
        lead.score = body.score
    if body.notes is not None:
        lead.notes = body.notes
    await db.flush()
    return lead
