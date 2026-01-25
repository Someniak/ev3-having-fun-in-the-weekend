"""I/O configuration endpoints."""

import json
from pathlib import Path

from fastapi import APIRouter

from app.models.io_config import DEFAULT_PORTS, IOConfiguration, PortConfig

router = APIRouter()

# Simple file-based storage for configuration
CONFIG_FILE = Path(__file__).parent.parent.parent / "data" / "io_config.json"


def _ensure_data_dir() -> None:
    """Ensure data directory exists."""
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)


def _load_config() -> IOConfiguration:
    """Load configuration from file."""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE) as f:
            data = json.load(f)
            return IOConfiguration(**data)
    return IOConfiguration(ports=DEFAULT_PORTS)


def _save_config(config: IOConfiguration) -> None:
    """Save configuration to file."""
    _ensure_data_dir()
    with open(CONFIG_FILE, "w") as f:
        json.dump(config.model_dump(), f, indent=2)


@router.get("/config")
async def get_io_config() -> IOConfiguration:
    """Get current I/O configuration."""
    return _load_config()


@router.put("/config")
async def update_io_config(config: IOConfiguration) -> IOConfiguration:
    """Update I/O configuration."""
    _save_config(config)
    return config


@router.get("/ports")
async def get_available_ports() -> list[PortConfig]:
    """Get list of available port configurations."""
    return DEFAULT_PORTS


@router.put("/ports/{port_id}")
async def update_port_config(port_id: str, port_config: PortConfig) -> IOConfiguration:
    """Update a specific port configuration."""
    config = _load_config()

    updated = False
    for i, port in enumerate(config.ports):
        if port.port == port_id:
            config.ports[i] = port_config
            updated = True
            break

    if not updated:
        config.ports.append(port_config)

    _save_config(config)
    return config


@router.post("/config/reset")
async def reset_io_config() -> IOConfiguration:
    """Reset I/O configuration to defaults."""
    config = IOConfiguration(ports=DEFAULT_PORTS)
    _save_config(config)
    return config
