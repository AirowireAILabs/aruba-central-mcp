"""Unit tests for MCP server."""

import pytest
from unittest.mock import AsyncMock, patch

from server.mcp_server import MCPServer
from tools.base import BaseTool


@pytest.mark.asyncio
async def test_mcp_server_initialization():
    """Test MCP server initialization."""
    server = MCPServer()
    
    assert server.server is not None
    assert server.server.name == "aruba-central-mcp"
    assert server._tool_instances == {}


@pytest.mark.asyncio
async def test_mcp_server_http_client_lazy_init():
    """Test HTTP client lazy initialization."""
    server = MCPServer()
    
    # HTTP client should be created on first access
    client = server.http_client
    assert client is not None
    
    # Subsequent access should return same instance
    assert server.http_client is client


@pytest.mark.asyncio
async def test_mcp_server_shutdown(mock_http_client):
    """Test MCP server shutdown."""
    server = MCPServer()
    server._http_client = mock_http_client
    
    # Add a mock tool instance
    server._tool_instances["test_tool"] = AsyncMock()
    
    # Shutdown should clean up resources
    await server.shutdown()
    
    # Tool instances should be cleared
    assert len(server._tool_instances) == 0
