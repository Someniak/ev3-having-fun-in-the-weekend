"""Program (saved code) models."""

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class Program(BaseModel):
    """A saved Python program for the Mindstorms."""

    id: UUID = Field(default_factory=uuid4)
    name: str
    description: str = ""
    code: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ProgramCreate(BaseModel):
    """Schema for creating a new program."""

    name: str
    description: str = ""
    code: str


class ProgramUpdate(BaseModel):
    """Schema for updating an existing program."""

    name: str | None = None
    description: str | None = None
    code: str | None = None


class ExecutionStatus(BaseModel):
    """Status of code execution."""

    is_running: bool = False
    program_id: UUID | None = None
    started_at: datetime | None = None
    output_lines: list[str] = Field(default_factory=list)
    error: str | None = None
