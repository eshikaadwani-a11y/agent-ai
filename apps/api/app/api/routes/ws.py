"""WebSocket endpoint streaming live agent events for a project."""

from __future__ import annotations

import asyncio
import contextlib

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.logging import get_logger
from app.realtime import event_bus

router = APIRouter(tags=["realtime"])
log = get_logger("ws")


@router.websocket("/ws/projects/{project_id}")
async def project_events(websocket: WebSocket, project_id: str) -> None:
    await websocket.accept()
    queue = event_bus.subscribe(project_id)
    await websocket.send_json({"type": "connection.ready", "projectId": project_id})

    async def heartbeat() -> None:
        while True:
            await asyncio.sleep(20)
            await websocket.send_json({"type": "ping"})

    hb = asyncio.create_task(heartbeat())
    try:
        while True:
            event = await queue.get()
            await websocket.send_json(event)
    except WebSocketDisconnect:
        log.info("ws_disconnect", project_id=project_id)
    except Exception as exc:  # pragma: no cover - defensive
        log.warning("ws_error", project_id=project_id, error=str(exc))
    finally:
        hb.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await hb
        event_bus.unsubscribe(project_id, queue)
