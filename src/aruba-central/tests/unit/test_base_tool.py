"""Unit tests for base tool class."""

import pytest
from unittest.mock import AsyncMock

from tools.base import BaseTool


class MockTool(BaseTool):
    """Mock tool implementation for testing."""
    
    @property
    def name(self) -> str:
        return "mock_tool"
    
    @property
    def description(self) -> str:
        return "A mock tool for testing"
    
    @property
    def input_schema(self):
        return {
            "type": "object",
            "properties": {
                "test_param": {"type": "string"}
            }
        }
    
    async def execute(self, arguments):
        return self.format_success([{"result": "success"}])


@pytest.fixture
def mock_tool(mock_http_client):
    """Create a mock tool instance."""
    return MockTool(mock_http_client)


def test_base_tool_properties(mock_tool):
    """Test base tool properties."""
    assert mock_tool.name == "mock_tool"
    assert mock_tool.description == "A mock tool for testing"
    assert "properties" in mock_tool.input_schema


def test_format_success():
    """Test format_success method."""
    data = [{"key": "value"}]
    result = BaseTool.format_success(data, "Success message")
    
    assert len(result) == 1
    assert result[0]["success"] is True
    assert result[0]["data"] == data
    assert result[0]["message"] == "Success message"


def test_format_error():
    """Test format_error method."""
    result = BaseTool.format_error("Error occurred", "ValueError")
    
    assert len(result) == 1
    assert result[0]["success"] is False
    assert result[0]["error"] == "Error occurred"
    assert result[0]["details"] == "ValueError"


def test_format_validation_error():
    """Test format_validation_error method."""
    result = BaseTool.format_validation_error("Invalid input")
    
    assert len(result) == 1
    assert result[0]["success"] is False
    assert result[0]["error"] == "Validation Error"
    assert result[0]["details"] == "Invalid input"


def test_coerce_string_to_int():
    """Test coerce_string_to_int method."""
    # Test with integer
    assert BaseTool.coerce_string_to_int(42, "test") == 42
    
    # Test with string
    assert BaseTool.coerce_string_to_int("42", "test") == 42
    
    # Test with invalid string
    with pytest.raises(ValueError):
        BaseTool.coerce_string_to_int("invalid", "test")
    
    # Test with wrong type
    with pytest.raises(ValueError):
        BaseTool.coerce_string_to_int(3.14, "test")


@pytest.mark.asyncio
async def test_mock_tool_execute(mock_tool):
    """Test mock tool execution."""
    result = await mock_tool.execute({"test_param": "value"})
    
    assert len(result) == 1
    assert result[0]["success"] is True
    assert result[0]["data"] == [{"result": "success"}]
