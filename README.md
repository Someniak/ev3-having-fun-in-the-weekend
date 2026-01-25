# LEGO Mindstorms Control Platform

A 3-part web application for configuring and programming LEGO Mindstorms via serial interface with real-time WebSocket visualization.

## Project Structure

```
edward-ideetje/
├── backend/           # FastAPI Python backend
│   ├── app/
│   │   ├── api/       # REST & WebSocket endpoints
│   │   ├── models/    # Pydantic schemas
│   │   ├── services/  # Business logic
│   │   └── utils/     # Helpers
│   └── pyproject.toml
└── frontend/          # React + Vite frontend
    ├── src/
    │   ├── components/
    │   └── hooks/
    └── package.json
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Features

- **Dashboard**: Real-time sensor readings and motor status
- **I/O Config**: Configure ports, sensors, and motors  
- **Code Editor**: Write and run Python programs with Monaco editor

## License

MIT
