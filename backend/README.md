# LEGO Mindstorms Control Platform - Backend

Python backend for controlling LEGO Mindstorms via serial interface with real-time WebSocket communication.

## Setup

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

## Running

```bash
# Development server with auto-reload
uvicorn app.main:app --reload --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## WebSocket

Connect to `ws://localhost:8000/ws` for real-time updates.

### Message Format

```json
{
  "type": "sensor_update | motor_status | config_change | execution_output | command | error",
  "payload": { ... },
  "timestamp": "2026-01-25T15:00:00Z"
}
```

### Commands

Send via WebSocket:
```json
{"type": "command", "payload": {"action": "connect", "params": {"port": "/dev/ttyUSB0"}}}
{"type": "command", "payload": {"action": "disconnect"}}
{"type": "command", "payload": {"action": "run_code", "params": {"code": "print('Hello')"}}}
{"type": "command", "payload": {"action": "stop_code"}}
{"type": "command", "payload": {"action": "enable_mock"}}
```

## Testing

```bash
pytest -v
```
