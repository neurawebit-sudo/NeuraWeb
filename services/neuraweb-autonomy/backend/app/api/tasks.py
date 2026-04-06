from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.task import Task
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas import TaskCreate, TaskUpdate, TaskOut
from app.middleware.auth import get_current_user
from app.services.events import broadcast

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

VALID_TRANSITIONS = {
    "pending": ["assigned", "cancelled"],
    "assigned": ["in_progress", "cancelled"],
    "in_progress": ["awaiting_approval", "completed", "failed", "cancelled"],
    "awaiting_approval": ["in_progress", "completed", "cancelled"],
    "failed": ["pending"],  # retry
    "completed": [],
    "cancelled": [],
}


@router.get("", response_model=list[TaskOut])
async def list_tasks(
    status: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    q = select(Task).order_by(Task.created_at.desc()).offset(offset).limit(limit)
    if status:
        q = q.where(Task.status == status)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/stats")
async def task_stats(db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    result = await db.execute(select(Task.status, func.count(Task.id)).group_by(Task.status))
    return {row[0]: row[1] for row in result.all()}


@router.post("", response_model=TaskOut, status_code=201)
async def create_task(
    body: TaskCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = Task(
        title=body.title,
        description=body.description,
        task_type=body.task_type,
        priority=body.priority,
        assigned_agent_id=body.assigned_agent_id,
        created_by=user.id,
        metadata_=body.metadata_ if body.metadata_ else {},
        schedule_cron=body.schedule_cron,
    )
    if body.assigned_agent_id:
        task.status = "assigned"
    db.add(task)
    await db.flush()

    log = AuditLog(
        event_type="task.created",
        actor_type="user",
        actor_id=user.id,
        resource_type="task",
        resource_id=task.id,
        message=f"Task '{task.title}' created",
    )
    db.add(log)
    await db.flush()

    await broadcast({"type": "task.created", "task_id": task.id, "title": task.title, "status": task.status})
    return task


@router.get("/{task_id}", response_model=TaskOut)
async def get_task(task_id: str, db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=TaskOut)
async def update_task(
    task_id: str,
    body: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if body.status and body.status != task.status:
        allowed = VALID_TRANSITIONS.get(task.status, [])
        if body.status not in allowed:
            raise HTTPException(status_code=400, detail=f"Cannot transition from '{task.status}' to '{body.status}'")
        task.status = body.status

    if body.title is not None:
        task.title = body.title
    if body.description is not None:
        task.description = body.description
    if body.priority is not None:
        task.priority = body.priority
    if body.assigned_agent_id is not None:
        task.assigned_agent_id = body.assigned_agent_id
        if task.status == "pending":
            task.status = "assigned"

    log = AuditLog(
        event_type="task.updated",
        actor_type="user",
        actor_id=user.id,
        resource_type="task",
        resource_id=task.id,
        message=f"Task '{task.title}' updated",
        details=body.model_dump(exclude_none=True),
    )
    db.add(log)
    await db.flush()

    await broadcast({"type": "task.updated", "task_id": task.id, "status": task.status})
    return task


@router.post("/{task_id}/retry", response_model=TaskOut)
async def retry_task(task_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "failed":
        raise HTTPException(status_code=400, detail="Only failed tasks can be retried")
    if task.retry_count >= task.max_retries:
        raise HTTPException(status_code=400, detail="Max retries exceeded")

    task.status = "pending"
    task.retry_count += 1
    task.error = None

    log = AuditLog(
        event_type="task.retried",
        actor_type="user",
        actor_id=user.id,
        resource_type="task",
        resource_id=task.id,
        message=f"Task '{task.title}' retried (attempt {task.retry_count})",
    )
    db.add(log)
    await db.flush()

    await broadcast({"type": "task.retried", "task_id": task.id})
    return task
