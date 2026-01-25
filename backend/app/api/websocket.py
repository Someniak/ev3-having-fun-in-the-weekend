"""WebSocket endpoint handler."""

import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.models.message import CommandPayload, MessageType
from app.services.executor import code_executor
from app.services.serial_manager import serial_manager
from app.services.ws_manager import ws_manager

logger = logging.getLogger(__name__)
router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """Main WebSocket endpoint for real-time communication."""
    await ws_manager.connect(websocket)

    # Send initial connection status
    await ws_manager.send_to(
        websocket,
        MessageType.CONNECTION_STATUS,
        {
            "connected": serial_manager.is_connected,
            "port": serial_manager.current_port,
        },
    )

    try:
        while True:
            data = await websocket.receive_text()
            await _handle_message(websocket, data)
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await ws_manager.disconnect(websocket)


async def _handle_message(websocket: WebSocket, data: str) -> None:
    """Handle incoming WebSocket message."""
    try:
        message = json.loads(data)
        msg_type = message.get("type")
        payload = message.get("payload", {})

        if msg_type == "command":
            await _handle_command(websocket, CommandPayload(**payload))
        else:
            logger.warning(f"Unknown message type: {msg_type}")

    except json.JSONDecodeError as e:
        await ws_manager.send_to(
            websocket,
            MessageType.ERROR,
            {"message": f"Invalid JSON: {e}"},
        )
    except Exception as e:
        await ws_manager.send_to(
            websocket,
            MessageType.ERROR,
            {"message": str(e)},
        )


async def _handle_command(websocket: WebSocket, command: CommandPayload) -> None:
    """Handle command messages from clients."""
    action = command.action

    if action == "connect":
        port = command.params.get("port")
        if port:
            await serial_manager.connect(port)

    elif action == "disconnect":
        await serial_manager.disconnect()

    elif action == "run_code":
        code = command.params.get("code", "")
        await code_executor.execute(code)

    elif action == "stop_code":
        await code_executor.stop()

    elif action == "enable_mock":
        serial_manager.enable_mock_mode()
        await ws_manager.send_to(
            websocket,
            MessageType.CONNECTION_STATUS,
            {"connected": True, "port": "mock", "mock": True},
        )

    elif action == "motor_run":
        port = command.params.get("port")
        speed = command.params.get("speed", 50)
        if port:
            await serial_manager.run_motor(port, speed)

    elif action == "motor_stop":
        port = command.params.get("port")
        if port:
            await serial_manager.stop_motor(port)

    else:
        await ws_manager.send_to(
            websocket,
            MessageType.ERROR,
            {"message": f"Unknown command: {action}"},
        )
