"""Serial port manager for Mindstorms communication."""

import asyncio
import logging
from typing import Any

import serial
import serial.tools.list_ports
from serial import SerialException

from app.config import settings
from app.models.message import MessageType, MotorStatus, SensorReading
from app.services.ws_manager import ws_manager

logger = logging.getLogger(__name__)


class SerialManager:
    """Manages serial port communication with LEGO Mindstorms."""

    def __init__(self) -> None:
        """Initialize the serial manager."""
        self._serial: serial.Serial | None = None
        self._port: str | None = None
        self._connected = False
        self._read_task: asyncio.Task[None] | None = None
        self._mock_mode = False

    @staticmethod
    def list_ports() -> list[dict[str, str]]:
        """List available serial ports."""
        ports = serial.tools.list_ports.comports()
        return [
            {
                "device": port.device,
                "description": port.description,
                "hwid": port.hwid,
            }
            for port in ports
        ]

    async def connect(self, port: str) -> bool:
        """Connect to the specified serial port."""
        if self._connected:
            await self.disconnect()

        try:
            self._serial = serial.Serial(
                port=port,
                baudrate=settings.serial_baudrate,
                timeout=settings.serial_timeout,
            )
            self._port = port
            self._connected = True
            self._read_task = asyncio.create_task(self._read_loop())

            await ws_manager.broadcast(
                MessageType.CONNECTION_STATUS,
                {"connected": True, "port": port},
            )
            logger.info(f"Connected to serial port: {port}")
            return True

        except SerialException as e:
            logger.error(f"Failed to connect to {port}: {e}")
            await ws_manager.broadcast(
                MessageType.ERROR,
                {"message": f"Failed to connect: {e}"},
            )
            return False

    async def disconnect(self) -> None:
        """Disconnect from the serial port."""
        self._connected = False

        if self._read_task:
            self._read_task.cancel()
            try:
                await self._read_task
            except asyncio.CancelledError:
                pass
            self._read_task = None

        if self._serial and self._serial.is_open:
            self._serial.close()
        self._serial = None
        self._port = None

        await ws_manager.broadcast(
            MessageType.CONNECTION_STATUS,
            {"connected": False, "port": None},
        )
        logger.info("Disconnected from serial port")

    async def send_command(self, command: bytes) -> bool:
        """Send a command to the Mindstorms unit."""
        if not self._connected or not self._serial:
            logger.warning("Cannot send command: not connected")
            return False

        try:
            self._serial.write(command)
            return True
        except SerialException as e:
            logger.error(f"Failed to send command: {e}")
            return False

    async def _read_loop(self) -> None:
        """Continuously read data from serial port and broadcast updates."""
        while self._connected and self._serial:
            try:
                if self._serial.in_waiting:
                    data = self._serial.readline()
                    await self._process_incoming_data(data)
                await asyncio.sleep(0.01)
            except SerialException as e:
                logger.error(f"Serial read error: {e}")
                await self.disconnect()
                break
            except asyncio.CancelledError:
                break

    async def _process_incoming_data(self, data: bytes) -> None:
        """Parse and broadcast incoming Mindstorms data."""
        try:
            decoded = data.decode("utf-8").strip()
            parsed = self._parse_mindstorms_response(decoded)
            if parsed:
                await ws_manager.broadcast(parsed["type"], parsed["payload"])
        except Exception as e:
            logger.error(f"Failed to process data: {e}")

    def _parse_mindstorms_response(self, data: str) -> dict[str, Any] | None:
        """Parse Mindstorms protocol response."""
        # Simple protocol: TYPE:PORT:VALUE
        # Example: SENSOR:1:42.5 or MOTOR:A:running:100
        parts = data.split(":")
        if len(parts) < 3:
            return None

        msg_type = parts[0].upper()

        if msg_type == "SENSOR":
            reading = SensorReading(
                port=parts[1],
                sensor_type=parts[2] if len(parts) > 3 else "unknown",
                value=float(parts[-1]) if parts[-1].replace(".", "").isdigit() else parts[-1],
            )
            return {
                "type": MessageType.SENSOR_UPDATE,
                "payload": reading.model_dump(),
            }

        if msg_type == "MOTOR":
            status = MotorStatus(
                port=parts[1],
                is_running=parts[2] == "running" if len(parts) > 2 else False,
                speed=int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else 0,
            )
            return {
                "type": MessageType.MOTOR_STATUS,
                "payload": status.model_dump(),
            }

        return None

    def enable_mock_mode(self) -> None:
        """Enable mock mode for development without hardware."""
        self._mock_mode = True
        self._connected = True
        logger.info("Mock mode enabled")

    @property
    def is_connected(self) -> bool:
        """Check if connected to a serial port."""
        return self._connected

    @property
    def current_port(self) -> str | None:
        """Get the current serial port."""
        return self._port


# Global serial manager instance
serial_manager = SerialManager()
