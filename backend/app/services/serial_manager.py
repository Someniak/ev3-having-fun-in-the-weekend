"""Serial port manager for Mindstorms communication."""

import asyncio
import logging
from typing import Any

import serial
import serial.tools.list_ports
from serial import SerialException

import socket
from app.config import settings
from app.models.message import MessageType, MotorStatus, SensorReading
from app.services.ws_manager import ws_manager
from app.services.ev3_protocol import EV3Protocol

logger = logging.getLogger(__name__)


class SerialManager:
    """Manages serial port communication with LEGO Mindstorms."""

    def __init__(self) -> None:
        """Initialize the manager."""
        self._serial: serial.Serial | None = None
        self._socket: socket.socket | None = None
        self._port: str | None = None
        self._connected = False
        self._read_task: asyncio.Task[None] | None = None
        self._mock_mode = False
        self._is_tcp = False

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
        """Connect to the specified port (Serial or TCP IP)."""
        if self._connected:
            await self.disconnect()

        # Check if port is an IP address
        if "." in port and not "/" in port:
            self._is_tcp = True
            try:
                self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self._socket.settimeout(2.0)
                self._socket.connect((port, 9999))
                # Set non-blocking for asyncio reading
                self._socket.setblocking(False)
                
                self._port = port
                self._connected = True
                self._read_task = asyncio.create_task(self._read_loop())

                await ws_manager.broadcast(
                    MessageType.CONNECTION_STATUS,
                    {"connected": True, "port": port},
                )
                logger.info(f"Connected to EV3 via TCP: {port}")
                return True
            except Exception as e:
                logger.error(f"Failed to connect to TCP {port}: {e}")
                await ws_manager.broadcast(
                    MessageType.ERROR,
                    {"message": f"Failed to connect: {e}"},
                )
                return False
        else:
            self._is_tcp = False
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
        
        if self._socket:
            self._socket.close()
        self._socket = None

        self._port = None

        await ws_manager.broadcast(
            MessageType.CONNECTION_STATUS,
            {"connected": False, "port": None},
        )
        logger.info("Disconnected from serial port")

    async def send_command(self, command: bytes) -> bool:
        """Send a raw command to the Mindstorms unit."""
        if not self._connected:
            logger.warning("Cannot send command: not connected")
            return False

        try:
            if self._is_tcp and self._socket:
                loop = asyncio.get_event_loop()
                # If command is binary (EV3 Direct), we might need updates to listener.
                # But wait, our listener expects TEXT based commands for MOTOR:A:RUN...
                # The EV3Protocol class generates BINARY.
                # If we are using the new listener script, we should send TEXT.
                # If we are using sending to socket, we should send what the listener expects.
                
                # Check command type. If it's bytes starting with 0x..., it's binary.
                # But our listener expects "MOTOR:A:RUN:..."
                
                # REVERT: The user wants to use EV3DEV.
                # My listener script (TCP) expects "MOTOR:..." text.
                # My EV3Protocol generates BINARY.
                
                # I need to handle this.
                # Ideally, I should convert the methods run_motor/stop_motor to send TEXT if TCP.
                
                # For now, let's assume I will fix run_motor/stop_motor to handle this logic.
                # sending raw bytes to the text-based listener might crash it or be ignored.
                
                await loop.sock_sendall(self._socket, command)
                return True
            elif self._serial:
                self._serial.write(command)
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to send command: {e}")
            return False

    async def run_motor(self, port: str, speed: int) -> bool:
        """Run a motor."""
        if self._is_tcp:
            # TCP Listener expects "MOTOR:A:RUN:50"
            command = f"MOTOR:{port.upper()}:RUN:{speed}\n".encode()
        else:
            # Serial/Direct Command expects Binary
            command = EV3Protocol.run_motor(port, speed)
            
        return await self.send_command(command)

    async def stop_motor(self, port: str) -> bool:
        """Stop a motor."""
        if self._is_tcp:
             command = f"MOTOR:{port.upper()}:STOP\n".encode()
        else:
             command = EV3Protocol.stop_motor(port)
             
        return await self.send_command(command)

    async def _read_loop(self) -> None:
        """Continuously read data from serial/socket and broadcast updates."""
        loop = asyncio.get_event_loop()
        while self._connected:
            try:
                if self._is_tcp and self._socket:
                    # Async socket read
                    data = await loop.sock_recv(self._socket, 1024)
                    if not data:
                        # Connection closed
                        logger.warning("TCP Connection closed by peer")
                        await self.disconnect()
                        break
                    
                    # Buffer handling simplified: process line by line
                    # In production, we'd need a proper buffer for partial packets
                    lines = data.decode("utf-8", errors="ignore").split("\n")
                    for line in lines:
                        if line.strip():
                            await self._process_incoming_data(line.encode())
                            
                elif self._serial:
                    if self._serial.in_waiting:
                        data = self._serial.readline()
                        await self._process_incoming_data(data)
                    await asyncio.sleep(0.01)
                else:
                    await asyncio.sleep(0.1)
                    
            except Exception as e:
                logger.error(f"Read error: {e}")
                await self.disconnect()
                break
            except asyncio.CancelledError:
                break

    async def _process_incoming_data(self, data: bytes) -> None:
        """Parse and broadcast incoming Mindstorms data."""
        try:
            decoded = data.decode("utf-8").strip()
            
            # Handle Handshake
            if decoded == "STATUS:CONNECTED":
                logger.info("Received Handshake from EV3")
                await ws_manager.broadcast(
                    MessageType.CONNECTION_STATUS,
                    {"connected": True, "port": self._port, "handshake": True},
                )
                return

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
