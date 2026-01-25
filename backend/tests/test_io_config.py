"""Tests for I/O configuration models and API."""

import pytest
from pydantic import ValidationError

from app.models.io_config import (
    DEFAULT_PORTS,
    IOConfiguration,
    MotorType,
    PortConfig,
    PortType,
    SensorType,
)


class TestPortConfig:
    """Tests for PortConfig model."""

    def test_create_motor_port(self) -> None:
        """Test creating a motor port configuration."""
        port = PortConfig(
            port="A",
            type=PortType.MOTOR,
            motor_type=MotorType.LARGE,
            name="Left Motor",
        )
        assert port.port == "A"
        assert port.type == PortType.MOTOR
        assert port.motor_type == MotorType.LARGE
        assert port.enabled is True

    def test_create_sensor_port(self) -> None:
        """Test creating a sensor port configuration."""
        port = PortConfig(
            port="1",
            type=PortType.SENSOR,
            sensor_type=SensorType.ULTRASONIC,
            name="Distance Sensor",
        )
        assert port.port == "1"
        assert port.type == PortType.SENSOR
        assert port.sensor_type == SensorType.ULTRASONIC

    def test_port_default_enabled(self) -> None:
        """Test that ports are enabled by default."""
        port = PortConfig(port="B", type=PortType.MOTOR)
        assert port.enabled is True

    def test_port_can_be_disabled(self) -> None:
        """Test that ports can be disabled."""
        port = PortConfig(port="C", type=PortType.MOTOR, enabled=False)
        assert port.enabled is False


class TestIOConfiguration:
    """Tests for IOConfiguration model."""

    def test_create_empty_config(self) -> None:
        """Test creating an empty configuration."""
        config = IOConfiguration()
        assert config.ports == []
        assert config.name == "Default Configuration"

    def test_create_config_with_ports(self) -> None:
        """Test creating configuration with ports."""
        ports = [
            PortConfig(port="A", type=PortType.MOTOR, motor_type=MotorType.LARGE),
            PortConfig(port="1", type=PortType.SENSOR, sensor_type=SensorType.TOUCH),
        ]
        config = IOConfiguration(ports=ports, name="Test Config")
        assert len(config.ports) == 2
        assert config.name == "Test Config"

    def test_default_ports_exist(self) -> None:
        """Test that default ports are defined."""
        assert len(DEFAULT_PORTS) == 8
        motor_ports = [p for p in DEFAULT_PORTS if p.type == PortType.MOTOR]
        sensor_ports = [p for p in DEFAULT_PORTS if p.type == PortType.SENSOR]
        assert len(motor_ports) == 4
        assert len(sensor_ports) == 4


class TestSensorTypes:
    """Tests for sensor type enumeration."""

    def test_all_sensor_types_exist(self) -> None:
        """Test that all expected sensor types are defined."""
        expected = {"touch", "color", "ultrasonic", "gyro", "infrared"}
        actual = {s.value for s in SensorType}
        assert actual == expected


class TestMotorTypes:
    """Tests for motor type enumeration."""

    def test_all_motor_types_exist(self) -> None:
        """Test that all expected motor types are defined."""
        expected = {"large", "medium"}
        actual = {m.value for m in MotorType}
        assert actual == expected
