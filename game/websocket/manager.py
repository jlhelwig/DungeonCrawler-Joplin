"""
ConnectionManager singleton — single source of truth for active WebSocket sessions.
Enforces per-client rate limiting and idle-timeout (Tier 1 S2 / Tier 2).
"""
import asyncio
import logging
import time
from collections import defaultdict
from typing import Optional

from fastapi import WebSocket

from gamedata.config import WS_IDLE_TIMEOUT_SECONDS, WS_RATE_LIMIT_PER_SECOND

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self) -> None:
        # session_id → WebSocket
        self._connections: dict[str, WebSocket] = {}
        # session_id → list of recent message timestamps (for rate limiting)
        self._rate_tracker: dict[str, list[float]] = defaultdict(list)
        # session_id → asyncio.Task for idle timeout
        self._timeout_tasks: dict[str, asyncio.Task] = {}  # type: ignore[type-arg]
        # session_id → last activity timestamp
        self._last_activity: dict[str, float] = {}

    async def connect(self, session_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[session_id] = websocket
        self._last_activity[session_id] = time.monotonic()
        self._timeout_tasks[session_id] = asyncio.create_task(
            self._idle_watchdog(session_id)
        )
        logger.info("WS connected: session=%s", session_id)

    async def disconnect(self, session_id: str) -> None:
        self._connections.pop(session_id, None)
        self._rate_tracker.pop(session_id, None)
        self._last_activity.pop(session_id, None)
        task = self._timeout_tasks.pop(session_id, None)
        if task and not task.done():
            task.cancel()
        logger.info("WS disconnected: session=%s", session_id)

    async def send(self, session_id: str, data: dict) -> None:
        ws = self._connections.get(session_id)
        if ws:
            await ws.send_json(data)

    def is_connected(self, session_id: str) -> bool:
        return session_id in self._connections

    def touch(self, session_id: str) -> None:
        self._last_activity[session_id] = time.monotonic()

    def check_rate_limit(self, session_id: str) -> bool:
        """Return True if the client is within rate limits, False if exceeded."""
        now = time.monotonic()
        timestamps = self._rate_tracker[session_id]
        # Keep only the last second's timestamps
        cutoff = now - 1.0
        self._rate_tracker[session_id] = [t for t in timestamps if t > cutoff]
        if len(self._rate_tracker[session_id]) >= WS_RATE_LIMIT_PER_SECOND:
            return False
        self._rate_tracker[session_id].append(now)
        return True

    async def _idle_watchdog(self, session_id: str) -> None:
        """Terminate idle connections after WS_IDLE_TIMEOUT_SECONDS."""
        await asyncio.sleep(WS_IDLE_TIMEOUT_SECONDS)
        ws = self._connections.get(session_id)
        if ws:
            logger.info("WS idle timeout: session=%s", session_id)
            await ws.close(code=1001, reason="Idle timeout")
            await self.disconnect(session_id)


manager = ConnectionManager()
