"""Mindstorms protocol helpers."""


def build_motor_command(port: str, action: str, speed: int = 0) -> bytes:
    """Build a motor control command."""
    cmd = f"MOTOR:{port.upper()}:{action.upper()}"
    if action.upper() == "RUN":
        cmd += f":{speed}"
    return (cmd + "\n").encode("utf-8")


def build_sensor_read_command(port: str) -> bytes:
    """Build a sensor read command."""
    return f"SENSOR:{port}:READ\n".encode("utf-8")


def parse_sensor_response(data: str) -> dict[str, str | float] | None:
    """Parse a sensor response from the Mindstorms unit."""
    # Expected format: SENSOR:PORT:TYPE:VALUE
    parts = data.strip().split(":")
    if len(parts) < 4 or parts[0] != "SENSOR":
        return None

    try:
        value = float(parts[3]) if "." in parts[3] else int(parts[3])
    except ValueError:
        value = parts[3]

    return {
        "port": parts[1],
        "type": parts[2],
        "value": value,
    }


def parse_motor_response(data: str) -> dict[str, str | int | bool] | None:
    """Parse a motor status response from the Mindstorms unit."""
    # Expected format: MOTOR:PORT:STATUS:SPEED:POSITION
    parts = data.strip().split(":")
    if len(parts) < 3 or parts[0] != "MOTOR":
        return None

    return {
        "port": parts[1],
        "status": parts[2],
        "speed": int(parts[3]) if len(parts) > 3 else 0,
        "position": int(parts[4]) if len(parts) > 4 else 0,
        "is_running": parts[2].lower() == "running",
    }
