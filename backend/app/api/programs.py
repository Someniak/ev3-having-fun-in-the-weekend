"""Program storage and execution endpoints."""

import json
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.models.program import ExecutionStatus, Program, ProgramCreate, ProgramUpdate
from app.services.executor import code_executor

router = APIRouter()

# Simple file-based storage for programs
PROGRAMS_FILE = Path(__file__).parent.parent.parent / "data" / "programs.json"


def _ensure_data_dir() -> None:
    """Ensure data directory exists."""
    PROGRAMS_FILE.parent.mkdir(parents=True, exist_ok=True)


def _load_programs() -> dict[str, Program]:
    """Load programs from file."""
    if PROGRAMS_FILE.exists():
        with open(PROGRAMS_FILE) as f:
            data = json.load(f)
            return {k: Program(**v) for k, v in data.items()}
    return {}


def _save_programs(programs: dict[str, Program]) -> None:
    """Save programs to file."""
    _ensure_data_dir()
    with open(PROGRAMS_FILE, "w") as f:
        data = {k: v.model_dump(mode="json") for k, v in programs.items()}
        json.dump(data, f, indent=2, default=str)


@router.get("")
async def list_programs() -> list[Program]:
    """List all saved programs."""
    programs = _load_programs()
    return list(programs.values())


@router.post("")
async def create_program(program: ProgramCreate) -> Program:
    """Create a new program."""
    programs = _load_programs()
    new_program = Program(**program.model_dump())
    programs[str(new_program.id)] = new_program
    _save_programs(programs)
    return new_program


@router.get("/{program_id}")
async def get_program(program_id: UUID) -> Program:
    """Get a program by ID."""
    programs = _load_programs()
    program = programs.get(str(program_id))
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    return program


@router.put("/{program_id}")
async def update_program(program_id: UUID, update: ProgramUpdate) -> Program:
    """Update an existing program."""
    programs = _load_programs()
    program = programs.get(str(program_id))
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    update_data = update.model_dump(exclude_unset=True)
    updated_program = program.model_copy(update=update_data)
    programs[str(program_id)] = updated_program
    _save_programs(programs)
    return updated_program


@router.delete("/{program_id}")
async def delete_program(program_id: UUID) -> dict[str, str]:
    """Delete a program."""
    programs = _load_programs()
    if str(program_id) not in programs:
        raise HTTPException(status_code=404, detail="Program not found")

    del programs[str(program_id)]
    _save_programs(programs)
    return {"status": "deleted"}


@router.post("/{program_id}/run")
async def run_program(program_id: UUID) -> ExecutionStatus:
    """Execute a saved program."""
    programs = _load_programs()
    program = programs.get(str(program_id))
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    return await code_executor.execute(program.code, program_id)


@router.post("/run")
async def run_code(code: str) -> ExecutionStatus:
    """Execute code directly without saving."""
    return await code_executor.execute(code)


@router.post("/stop")
async def stop_execution() -> dict[str, bool]:
    """Stop the currently running program."""
    stopped = await code_executor.stop()
    return {"stopped": stopped}


@router.get("/execution/status")
async def get_execution_status() -> ExecutionStatus:
    """Get current execution status."""
    return code_executor.status
