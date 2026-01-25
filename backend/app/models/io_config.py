"""I/O configuration models."""

from enum import Enum

from pydantic import BaseModel, Field


class PortType(str, Enum):
    """Port type enumeration."""

    MOTOR = "motor"
    SENSOR = "sensor"


class SensorType(str, Enum):
    """Sensor type enumeration."""

    TOUCH = "touch"
    COLOR = "color"
    ULTRASONIC = "ultrasonic"
    GYRO = "gyro"
    INFRARED = "infrared"


class MotorType(str, Enum):
    """Motor type enumeration."""

    LARGE = "large"
    MEDIUM = "medium"


class PortConfig(BaseModel):
    """Configuration for a single port."""

    port: str = Field(description="Port identifier (A-D for motors, 1-4 for sensors)")
    type: PortType
    sensor_type: SensorType | None = None
    motor_type: MotorType | None = None
    name: str = Field(default="", description="User-friendly label")
    enabled: bool = True


class IOConfiguration(BaseModel):
    """Complete I/O configuration for the Mindstorms unit."""

    ports: list[PortConfig] = Field(default_factory=list)
    name: str = Field(default="Default Configuration")
    description: str = ""


# Default EV3 port configuration
DEFAULT_PORTS = [
    PortConfig(port="A", type=PortType.MOTOR, motor_type=MotorType.LARGE, name="Motor A"),
    PortConfig(port="B", type=PortType.MOTOR, motor_type=MotorType.LARGE, name="Motor B"),
    PortConfig(port="C", type=PortType.MOTOR, motor_type=MotorType.MEDIUM, name="Motor C"),
    PortConfig(port="D", type=PortType.MOTOR, motor_type=MotorType.MEDIUM, name="Motor D"),
    PortConfig(port="1", type=PortType.SENSOR, sensor_type=SensorType.TOUCH, name="Sensor 1"),
    PortConfig(port="2", type=PortType.SENSOR, sensor_type=SensorType.COLOR, name="Sensor 2"),
    PortConfig(port="3", type=PortType.SENSOR, sensor_type=SensorType.ULTRASONIC, name="Sensor 3"),
    PortConfig(port="4", type=PortType.SENSOR, sensor_type=SensorType.GYRO, name="Sensor 4"),
]
