"""WebSocket connection manager."""

import asyncio
import logging
from datetime import datetime
from typing import Any

from fastapi import WebSocket

from app.models.message import MessageType, WSMessage

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manages WebSocket connections and message broadcasting."""

    def __init__(self) -> None:
        """Initialize the WebSocket manager."""
        self._connections: set[WebSocket] = set()
        self._lock = asyncio.Lock()
        self._running = False

    async def start(self) -> None:
        """Start the WebSocket manager."""
        self._running = True
        logger.info("WebSocket manager started")

    async def stop(self) -> None:
        """Stop the WebSocket manager and close all connections."""
        self._running = False
        async with self._lock:
            for ws in list(self._connections):
                await self._safe_close(ws)
            self._connections.clear()
        logger.info("WebSocket manager stopped")

    async def connect(self, websocket: WebSocket) -> None:
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)
        logger.info(f"Client connected. Total connections: {len(self._connections)}")

    async def disconnect(self, websocket: WebSocket) -> None:
        """Remove a WebSocket connection."""
        async with self._lock:
            self._connections.discard(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self._connections)}")

    async def broadcast(self, message_type: MessageType, payload: dict[str, Any]) -> None:
        """Broadcast a message to all connected clients."""
        message = WSMessage(
            type=message_type,
            payload=payload,
            timestamp=datetime.utcnow(),
        )
        await self._broadcast_raw(message.model_dump_json())

    async def _broadcast_raw(self, data: str) -> None:
        """Broadcast raw string data to all connections."""
        async with self._lock:
            dead_connections: list[WebSocket] = []
            for ws in self._connections:
                try:
                    await ws.send_text(data)
                except Exception:
                    dead_connections.append(ws)

            for ws in dead_connections:
                self._connections.discard(ws)

    async def send_to(self, websocket: WebSocket, message_type: MessageType, payload: dict[str, Any]) -> None:
        """Send a message to a specific client."""
        message = WSMessage(
            type=message_type,
            payload=payload,
            timestamp=datetime.utcnow(),
        )
        try:
            await websocket.send_text(message.model_dump_json())
        except Exception as e:
            logger.error(f"Failed to send message: {e}")

    async def _safe_close(self, websocket: WebSocket) -> None:
        """Safely close a WebSocket connection."""
        try:
            await websocket.close()
        except Exception:
            pass

    @property
    def connection_count(self) -> int:
        """Return the number of active connections."""
        return len(self._connections)


# Global WebSocket manager instance
ws_manager = WebSocketManager()
