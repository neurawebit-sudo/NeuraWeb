"""WebSocket event broadcasting service."""
import json
import asyncio
from fastapi import WebSocket
import structlog

logger = structlog.get_logger()

# Connected WebSocket clients
_clients: set[WebSocket] = set()


def register_client(ws: WebSocket):
    _clients.add(ws)


def unregister_client(ws: WebSocket):
    _clients.discard(ws)


async def broadcast(event: dict):
    """Broadcast an event to all connected WebSocket clients."""
    if not _clients:
        return
    message = json.dumps(event, default=str)
    disconnected = set()
    for ws in _clients:
        try:
            await ws.send_text(message)
        except Exception:
            disconnected.add(ws)
    for ws in disconnected:
        _clients.discard(ws)
