"""Sandboxed Python code executor."""

import asyncio
import io
import logging
import sys
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from typing import Any
from uuid import UUID

from RestrictedPython import compile_restricted, safe_builtins

from app.config import settings
from app.models.message import MessageType
from app.models.program import ExecutionStatus
from app.services.serial_manager import serial_manager
from app.services.ws_manager import ws_manager

logger = logging.getLogger(__name__)


class MindstormsAPI:
    """Safe API exposed to user code for controlling Mindstorms."""

    def __init__(self, output_callback: Any) -> None:
        """Initialize the Mindstorms API."""
        self._output = output_callback

    async def motor_run(self, port: str, speed: int = 50) -> None:
        """Run a motor at the specified speed."""
        command = f"MOTOR:{port.upper()}:RUN:{speed}\n".encode()
        await serial_manager.send_command(command)
        self._output(f"Motor {port} running at speed {speed}")

    async def motor_stop(self, port: str) -> None:
        """Stop a motor."""
        command = f"MOTOR:{port.upper()}:STOP\n".encode()
        await serial_manager.send_command(command)
        self._output(f"Motor {port} stopped")

    async def read_sensor(self, port: str) -> float:
        """Read a sensor value (mock implementation)."""
        self._output(f"Reading sensor on port {port}")
        return 0.0

    def print(self, *args: Any) -> None:
        """Safe print function."""
        message = " ".join(str(arg) for arg in args)
        self._output(message)

    def sleep(self, seconds: float) -> None:
        """Safe sleep function (max 10 seconds)."""
        import time
        time.sleep(min(seconds, 10.0))


class CodeExecutor:
    """Executes user Python code in a sandboxed environment."""

    def __init__(self) -> None:
        """Initialize the code executor."""
        self._current_execution: asyncio.Task[None] | None = None
        self._status = ExecutionStatus()

    def _build_safe_globals(self, output_callback: Any) -> dict[str, Any]:
        """Build restricted globals for code execution."""
        api = MindstormsAPI(output_callback)

        def _print_factory():
            """Factory for RestrictedPython's _print_ function."""
            def _print_(*args, **kwargs):
                message = " ".join(str(arg) for arg in args)
                output_callback(message)
            return _print_

        safe_globals = {
            "__builtins__": safe_builtins,
            "_print_": _print_factory(),  # RestrictedPython transforms print() to _print_()
            "print": api.print,
            "sleep": api.sleep,
            "motor_run": api.motor_run,
            "motor_stop": api.motor_stop,
            "read_sensor": api.read_sensor,
            "range": range,
            "len": len,
            "abs": abs,
            "min": min,
            "max": max,
            "sum": sum,
            "int": int,
            "float": float,
            "str": str,
            "bool": bool,
            "list": list,
            "dict": dict,
            "tuple": tuple,
            "True": True,
            "False": False,
            "None": None,
        }
        return safe_globals

    async def execute(self, code: str, program_id: UUID | None = None) -> ExecutionStatus:
        """Execute user code in a sandboxed environment."""
        if self._status.is_running:
            return ExecutionStatus(
                is_running=True,
                error="Another program is already running",
            )

        self._status = ExecutionStatus(
            is_running=True,
            program_id=program_id,
            started_at=datetime.utcnow(),
        )

        try:
            self._current_execution = asyncio.create_task(
                self._run_code(code)
            )
            await asyncio.wait_for(
                self._current_execution,
                timeout=settings.execution_timeout,
            )
        except asyncio.TimeoutError:
            self._status.error = "Execution timed out"
            await self._broadcast_output("Error: Execution timed out")
        except asyncio.CancelledError:
            self._status.error = "Execution cancelled"
            await self._broadcast_output("Execution cancelled by user")
        except Exception as e:
            self._status.error = str(e)
            await self._broadcast_output(f"Error: {e}")
        finally:
            self._status.is_running = False
            self._current_execution = None

        return self._status

    async def _run_code(self, code: str) -> None:
        """Compile and execute restricted Python code."""
        try:
            byte_code = compile_restricted(
                code,
                filename="<user_code>",
                mode="exec",
            )
        except SyntaxError as e:
            await self._broadcast_output(f"Syntax Error: {e}")
            raise

        # Handle both old API (returns object with .code/.errors) and new API (returns code directly)
        if hasattr(byte_code, "errors") and byte_code.errors:
            errors = "\n".join(byte_code.errors)
            await self._broadcast_output(f"Compilation errors:\n{errors}")
            raise RuntimeError(errors)

        # Get the actual code object
        code_obj = byte_code.code if hasattr(byte_code, "code") else byte_code

        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()

        def output_callback(message: str) -> None:
            """Capture and broadcast output."""
            self._status.output_lines.append(message)
            asyncio.create_task(self._broadcast_output(message))

        safe_globals = self._build_safe_globals(output_callback)

        with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
            exec(code_obj, safe_globals)

        if stdout_capture.getvalue():
            for line in stdout_capture.getvalue().strip().split("\n"):
                await self._broadcast_output(line)

    async def _broadcast_output(self, line: str) -> None:
        """Broadcast execution output via WebSocket."""
        await ws_manager.broadcast(
            MessageType.EXECUTION_OUTPUT,
            {"line": line, "timestamp": datetime.utcnow().isoformat()},
        )

    async def stop(self) -> bool:
        """Stop the currently running execution."""
        if self._current_execution and not self._current_execution.done():
            self._current_execution.cancel()
            return True
        return False

    @property
    def status(self) -> ExecutionStatus:
        """Get current execution status."""
        return self._status


# Global code executor instance
code_executor = CodeExecutor()
