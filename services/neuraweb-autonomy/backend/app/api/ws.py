from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.events import register_client, unregister_client

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    register_client(ws)
    try:
        while True:
            # Keep connection alive, ignore client messages
            await ws.receive_text()
    except WebSocketDisconnect:
        unregister_client(ws)
