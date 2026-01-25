"""Serial port discovery and management endpoints."""

from fastapi import APIRouter, HTTPException

from app.services.serial_manager import serial_manager

router = APIRouter()


@router.get("/ports")
async def list_serial_ports() -> list[dict[str, str]]:
    """List available serial ports on the system."""
    return serial_manager.list_ports()


@router.post("/connect")
async def connect_serial(port: str) -> dict[str, bool | str]:
    """Connect to a serial port."""
    success = await serial_manager.connect(port)
    if not success:
        raise HTTPException(status_code=400, detail=f"Failed to connect to {port}")
    return {"connected": True, "port": port}


@router.post("/disconnect")
async def disconnect_serial() -> dict[str, bool]:
    """Disconnect from the current serial port."""
    await serial_manager.disconnect()
    return {"connected": False}


@router.get("/status")
async def serial_status() -> dict[str, bool | str | None]:
    """Get current serial connection status."""
    return {
        "connected": serial_manager.is_connected,
        "port": serial_manager.current_port,
    }


@router.post("/mock")
async def enable_mock_mode() -> dict[str, str]:
    """Enable mock mode for development without hardware."""
    serial_manager.enable_mock_mode()
    return {"status": "mock mode enabled"}
