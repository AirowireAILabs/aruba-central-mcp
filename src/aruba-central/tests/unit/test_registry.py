"""Unit tests for tool registry."""

import pytest
from tools.registry import get_tools, discover_tools


def test_get_tools_static_mode():
    """Test getting tools in static mode."""
    tools = get_tools(mode="static")
    
    # Should return 9 tools
    assert len(tools) == 9
    
    # Check that all expected tools are present
    tool_names = [tool.__name__ for tool in tools]
    assert "GetAccessPointsTool" in tool_names
    assert "GetSwitchesTool" in tool_names
    assert "GetGatewaysTool" in tool_names
    assert "GetClientsTool" in tool_names
    assert "GetSitesTool" in tool_names
    assert "GetGroupsTool" in tool_names
    assert "GetAlertsTool" in tool_names
    assert "GetNetworksTool" in tool_names
    assert "GetDeviceHealthTool" in tool_names


def test_get_tools_dynamic_mode():
    """Test getting tools in dynamic mode."""
    tools = get_tools(mode="dynamic")
    
    # Should discover tools dynamically
    assert len(tools) >= 9


def test_get_tools_invalid_mode():
    """Test getting tools with invalid mode defaults to static."""
    tools = get_tools(mode="invalid")
    
    # Should default to static mode
    assert len(tools) == 9


def test_discover_tools():
    """Test dynamic tool discovery."""
    tools = discover_tools()
    
    # Should discover all implementation tools
    assert len(tools) >= 9
    
    # Verify all tools are BaseTool subclasses
    from tools.base import BaseTool
    for tool in tools:
        assert issubclass(tool, BaseTool)
