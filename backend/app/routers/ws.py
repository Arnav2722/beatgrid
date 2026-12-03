import asyncio
import json
from typing import Dict, List

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["websocket"])

# In-process pub/sub: mix_id → list of active WebSockets
_subscribers: Dict[int, List[WebSocket]] = {}


def register_ws(mix_id: int, ws: WebSocket):
    _subscribers.setdefault(mix_id, []).append(ws)


def unregister_ws(mix_id: int, ws: WebSocket):
    subs = _subscribers.get(mix_id, [])
    if ws in subs:
        subs.remove(ws)


async def broadcast_progress(mix_id: int, progress: int, stage: str):
    """Send a progress update to all WebSocket subscribers for a mix."""
    message = json.dumps({"progress": progress, "stage": stage})
    dead = []
    for ws in _subscribers.get(mix_id, []):
        try:
            await ws.send_text(message)
        except Exception:
            dead.append(ws)
    for ws in dead:
        unregister_ws(mix_id, ws)


@router.websocket("/ws/mixes/{mix_id}")
async def mix_progress_ws(mix_id: int, websocket: WebSocket):
    await websocket.accept()
    register_ws(mix_id, websocket)
    try:
        # Keep the connection alive; server pushes updates
        while True:
            # Wait for client ping or disconnection
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                if data == "ping":
                    await websocket.send_text(json.dumps({"pong": True}))
            except asyncio.TimeoutError:
                # Send a keepalive ping to prevent proxy timeouts
                await websocket.send_text(json.dumps({"keepalive": True}))
    except WebSocketDisconnect:
        pass
    finally:
        unregister_ws(mix_id, websocket)
