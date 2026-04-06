from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.approval import Approval
from app.models.task import Task
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas import ApprovalCreate, ApprovalDecision, ApprovalOut
from app.middleware.auth import get_current_user
from app.services.events import broadcast

router = APIRouter(prefix="/api/approvals", tags=["approvals"])


@router.get("", response_model=list[ApprovalOut])
async def list_approvals(
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    q = select(Approval).order_by(Approval.created_at.desc())
    if status:
        q = q.where(Approval.status == status)
    result = await db.execute(q)
    return result.scalars().all()


@router.post("", response_model=ApprovalOut, status_code=201)
async def create_approval(
    body: ApprovalCreate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    # Verify task exists
    task_result = await db.execute(select(Task).where(Task.id == body.task_id))
    task = task_result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    approval = Approval(
        task_id=body.task_id,
        requested_by_agent=body.requested_by_agent,
        action_type=body.action_type,
        action_description=body.action_description,
        action_payload=body.action_payload,
    )
    db.add(approval)

    # Move task to awaiting_approval
    if task.status == "in_progress":
        task.status = "awaiting_approval"

    await db.flush()

    log = AuditLog(
        event_type="approval.requested",
        actor_type="agent" if body.requested_by_agent else "system",
        actor_id=body.requested_by_agent,
        resource_type="approval",
        resource_id=approval.id,
        message=f"Approval requested: {body.action_description}",
    )
    db.add(log)
    await db.flush()

    await broadcast({
        "type": "approval.requested",
        "approval_id": approval.id,
        "task_id": body.task_id,
        "action_type": body.action_type,
    })
    return approval


@router.post("/{approval_id}/decide", response_model=ApprovalOut)
async def decide_approval(
    approval_id: str,
    body: ApprovalDecision,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if body.status not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Status must be 'approved' or 'rejected'")

    result = await db.execute(select(Approval).where(Approval.id == approval_id))
    approval = result.scalar_one_or_none()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    if approval.status != "pending":
        raise HTTPException(status_code=400, detail="Approval already decided")

    approval.status = body.status
    approval.decided_by = user.id
    approval.decision_note = body.decision_note

    # Update associated task
    task_result = await db.execute(select(Task).where(Task.id == approval.task_id))
    task = task_result.scalar_one_or_none()
    if task and task.status == "awaiting_approval":
        task.status = "in_progress" if body.status == "approved" else "cancelled"

    log = AuditLog(
        event_type=f"approval.{body.status}",
        actor_type="user",
        actor_id=user.id,
        resource_type="approval",
        resource_id=approval.id,
        message=f"Approval {body.status}: {approval.action_description}",
    )
    db.add(log)
    await db.flush()

    await broadcast({
        "type": f"approval.{body.status}",
        "approval_id": approval.id,
        "task_id": approval.task_id,
    })
    return approval
