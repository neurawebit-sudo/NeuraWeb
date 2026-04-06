from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.task import Task
from app.models.audit_log import AuditLog
from app.schemas import WebhookPayload
from app.services.events import broadcast

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


@router.post("/ingest")
async def ingest_webhook(body: WebhookPayload, db: AsyncSession = Depends(get_db)):
    """Ingest external webhooks and optionally create tasks from them."""
    log = AuditLog(
        event_type="webhook.received",
        actor_type="system",
        resource_type="webhook",
        message=f"Webhook from {body.source}: {body.event_type}",
        details={"source": body.source, "event_type": body.event_type, "data": body.data},
    )
    db.add(log)

    # Auto-create a task for certain webhook types
    task = None
    if body.event_type in ("new_lead", "support_request", "alert"):
        task = Task(
            title=f"[Webhook] {body.event_type} from {body.source}",
            description=str(body.data),
            task_type="custom",
            priority=3 if body.event_type == "alert" else 5,
            metadata_=body.data,
        )
        db.add(task)
        await db.flush()

        await broadcast({"type": "task.created", "task_id": task.id, "source": "webhook"})

    await db.flush()
    return {"status": "received", "task_created": task.id if task else None}
