"""WebSocket message schemas."""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class MessageType(str, Enum):
    """WebSocket message types."""

    SENSOR_UPDATE = "sensor_update"
    MOTOR_STATUS = "motor_status"
    CONFIG_CHANGE = "config_change"
    EXECUTION_OUTPUT = "execution_output"
    COMMAND = "command"
    ERROR = "error"
    CONNECTION_STATUS = "connection_status"


class WSMessage(BaseModel):
    """Base WebSocket message."""

    type: MessageType
    payload: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class SensorReading(BaseModel):
    """Sensor reading payload."""

    port: str
    sensor_type: str
    value: float | int | str
    unit: str = ""


class MotorStatus(BaseModel):
    """Motor status payload."""

    port: str
    position: int = 0
    speed: int = 0
    is_running: bool = False


class CommandPayload(BaseModel):
    """Command message payload."""

    action: str
    target: str | None = None
    params: dict[str, Any] = Field(default_factory=dict)
