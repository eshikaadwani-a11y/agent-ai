"""In-process pub/sub used to fan events out to WebSocket subscribers.

Each project has a set of asyncio queues (one per connected client). The
orchestrator publishes events; the WebSocket route drains the queue. For a
multi-instance deployment, swap the in-memory store for Redis pub/sub.
"""

from __future__ import annotations

import asyncio
import contextlib
from collections import defaultdict
from typing import Any


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, set[asyncio.Queue]] = defaultdict(set)

    def subscribe(self, project_id: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue(maxsize=1000)
        self._subscribers[project_id].add(queue)
        return queue

    def unsubscribe(self, project_id: str, queue: asyncio.Queue) -> None:
        self._subscribers[project_id].discard(queue)
        if not self._subscribers[project_id]:
            self._subscribers.pop(project_id, None)

    async def publish(self, project_id: str, event: dict[str, Any]) -> None:
        for queue in list(self._subscribers.get(project_id, set())):
            # Drop events for slow consumers rather than blocking the producer.
            with contextlib.suppress(asyncio.QueueFull):
                queue.put_nowait(event)

    def subscriber_count(self, project_id: str) -> int:
        return len(self._subscribers.get(project_id, set()))


event_bus = EventBus()
