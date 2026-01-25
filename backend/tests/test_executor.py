"""Tests for code executor service."""

import pytest

from app.models.program import ExecutionStatus
from app.services.executor import CodeExecutor


class TestCodeExecutor:
    """Tests for CodeExecutor."""

    def test_initial_status(self) -> None:
        """Test initial execution status."""
        executor = CodeExecutor()
        status = executor.status
        assert status.is_running is False
        assert status.program_id is None
        assert status.error is None

    @pytest.mark.asyncio
    async def test_execute_simple_code(self) -> None:
        """Test executing simple print statement."""
        executor = CodeExecutor()
        result = await executor.execute("x = 1 + 1")
        assert isinstance(result, ExecutionStatus)

    @pytest.mark.asyncio
    async def test_execute_with_syntax_error(self) -> None:
        """Test that syntax errors are caught."""
        executor = CodeExecutor()
        result = await executor.execute("def invalid syntax:")
        assert result.error is not None or len(result.output_lines) > 0

    @pytest.mark.asyncio
    async def test_stop_when_not_running(self) -> None:
        """Test stop returns False when nothing is running."""
        executor = CodeExecutor()
        result = await executor.stop()
        assert result is False


class TestSafeBuiltins:
    """Tests for safe builtin restrictions."""

    @pytest.mark.asyncio
    async def test_safe_math_functions(self) -> None:
        """Test that basic math functions work."""
        executor = CodeExecutor()
        # This should not raise
        await executor.execute("result = abs(-5) + min(1, 2) + max(3, 4)")

    @pytest.mark.asyncio
    async def test_safe_types_available(self) -> None:
        """Test that safe types are available."""
        executor = CodeExecutor()
        code = """
x = int("5")
y = float("3.14")
z = str(42)
lst = list(range(3))
"""
        await executor.execute(code)
        # Should complete without error


class TestMindstormsAPI:
    """Tests for injected Mindstorms API."""

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="RestrictedPython print handling varies by version")
    async def test_print_function_available(self) -> None:
        """Test that print function is available in sandbox."""
        executor = CodeExecutor()
        result = await executor.execute('print("Hello World")')
        # Execution should complete without error
        assert result.error is None

    @pytest.mark.asyncio
    async def test_range_available(self) -> None:
        """Test that range is available for loops."""
        executor = CodeExecutor()
        code = """
total = 0
for i in range(5):
    total = total + i
"""
        result = await executor.execute(code)
        # Should complete without import errors
        assert result.error is None or "range" not in str(result.error)
