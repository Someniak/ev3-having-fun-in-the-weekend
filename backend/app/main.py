"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import io_config, programs, serial_ports, websocket
from app.config import settings
from app.services.serial_manager import serial_manager
from app.services.ws_manager import ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler for startup and shutdown."""
    # Startup: initialize services
    await ws_manager.start()
    yield
    # Shutdown: cleanup services
    await serial_manager.disconnect()
    await ws_manager.stop()


app = FastAPI(
    title=settings.app_name,
    description="Control and program LEGO Mindstorms via serial interface",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(websocket.router, tags=["WebSocket"])
app.include_router(serial_ports.router, prefix="/api/serial", tags=["Serial Ports"])
app.include_router(io_config.router, prefix="/api/io", tags=["I/O Configuration"])
app.include_router(programs.router, prefix="/api/programs", tags=["Programs"])


@app.get("/api/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy"}
