"""Tests for serial manager service."""

import pytest

from app.services.serial_manager import SerialManager


class TestSerialManager:
    """Tests for SerialManager."""

    def test_initial_state(self) -> None:
        """Test initial state of serial manager."""
        manager = SerialManager()
        assert manager.is_connected is False
        assert manager.current_port is None

    def test_list_ports_returns_list(self) -> None:
        """Test that list_ports returns a list."""
        ports = SerialManager.list_ports()
        assert isinstance(ports, list)
        # Each port should be a dict with expected keys
        for port in ports:
            assert "device" in port
            assert "description" in port
            assert "hwid" in port

    def test_mock_mode_connects(self) -> None:
        """Test that mock mode marks as connected."""
        manager = SerialManager()
        manager.enable_mock_mode()
        assert manager.is_connected is True

    @pytest.mark.asyncio
    async def test_disconnect_when_not_connected(self) -> None:
        """Test disconnect when not connected doesn't error."""
        manager = SerialManager()
        await manager.disconnect()
        assert manager.is_connected is False

    @pytest.mark.asyncio
    async def test_send_command_fails_when_not_connected(self) -> None:
        """Test that send_command returns False when not connected."""
        manager = SerialManager()
        result = await manager.send_command(b"TEST")
        assert result is False


class TestProtocolParsing:
    """Tests for Mindstorms protocol parsing."""

    def test_parse_sensor_response(self) -> None:
        """Test parsing sensor response."""
        manager = SerialManager()
        result = manager._parse_mindstorms_response("SENSOR:1:touch:1")
        assert result is not None
        assert result["type"].value == "sensor_update"
        assert result["payload"]["port"] == "1"

    def test_parse_motor_response(self) -> None:
        """Test parsing motor response."""
        manager = SerialManager()
        result = manager._parse_mindstorms_response("MOTOR:A:running:50")
        assert result is not None
        assert result["type"].value == "motor_status"
        assert result["payload"]["port"] == "A"
        assert result["payload"]["is_running"] is True

    def test_parse_invalid_response(self) -> None:
        """Test parsing invalid response returns None."""
        manager = SerialManager()
        result = manager._parse_mindstorms_response("INVALID")
        assert result is None

    def test_parse_short_response(self) -> None:
        """Test parsing too-short response returns None."""
        manager = SerialManager()
        result = manager._parse_mindstorms_response("X:Y")
        assert result is None
