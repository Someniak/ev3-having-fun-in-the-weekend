"""Application configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "LEGO Mindstorms Control Platform"
    debug: bool = True

    # Serial port settings
    serial_baudrate: int = 115200
    serial_timeout: float = 1.0

    # WebSocket settings
    ws_heartbeat_interval: float = 5.0

    # Code execution settings
    execution_timeout: int = 30

    # CORS settings
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    class Config:
        """Pydantic settings configuration."""

        env_prefix = "MINDSTORMS_"


settings = Settings()
