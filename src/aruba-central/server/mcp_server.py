"""MCP server implementation for Aruba Central."""

import json
from typing import Any, Dict, List, Optional

from mcp.server import Server
from loguru import logger

from config.settings import get_settings
from tools.base import BaseTool
from tools.registry import get_tools
from utils.http_client import ArubaCentralHttpClient, get_http_client


class MCPServer:
    """MCP server for Aruba Central network management."""

    def __init__(self):
        """Initialize MCP server."""
        self.settings = get_settings()
        self.server = Server("aruba-central-mcp")
        self._http_client: Optional[ArubaCentralHttpClient] = None
        self._tool_instances: Dict[str, BaseTool] = {}
        
        # Register handlers
        self._register_handlers()

    @property
    def http_client(self) -> ArubaCentralHttpClient:
        """Get or create HTTP client (lazy initialization)."""
        if self._http_client is None:
            self._http_client = get_http_client()
        return self._http_client

    def _register_handlers(self) -> None:
        """Register MCP protocol handlers."""
        
        @self.server.list_tools()
        async def list_tools() -> List[Dict[str, Any]]:
            """List all available tools."""
            tool_classes = get_tools(mode=self.settings.mcp_tool_mode)
            
            tools = []
            for tool_class in tool_classes:
                # Instantiate tool to get metadata
                tool_instance = tool_class(self.http_client)
                
                # Cache instance for later use
                self._tool_instances[tool_instance.name] = tool_instance
                
                tools.append({
                    "name": tool_instance.name,
                    "description": tool_instance.description,
                    "inputSchema": tool_instance.input_schema,
                })
            
            logger.info(f"Listed {len(tools)} tools")
            return tools

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[Dict[str, Any]]:
            """Execute a tool by name with given arguments."""
            logger.info(f"Calling tool: {name}")
            logger.debug(f"Arguments: {json.dumps(arguments, indent=2)}")
            
            # Get tool instance
            tool = self._tool_instances.get(name)
            
            if tool is None:
                error_msg = f"Unknown tool: {name}"
                logger.error(error_msg)
                return BaseTool.format_error(error_msg)
            
            try:
                # Execute tool
                result = await tool.execute(arguments)
                logger.info(f"Tool {name} executed successfully")
                logger.debug(f"Result: {json.dumps(result, indent=2)}")
                return result
                
            except ValueError as e:
                # Validation error
                logger.warning(f"Validation error in tool {name}: {e}")
                return tool.format_validation_error(str(e))
                
            except Exception as e:
                # Other errors
                logger.error(f"Error executing tool {name}: {e}", exc_info=True)
                return tool.format_error(str(e), type(e).__name__)

    async def shutdown(self) -> None:
        """Gracefully shutdown the server and clean up resources."""
        logger.info("Shutting down MCP server...")
        
        # Close HTTP client
        if self._http_client:
            await self._http_client.close()
            self._http_client = None
        
        # Clear tool instances
        self._tool_instances.clear()
        
        logger.info("MCP server shutdown complete")
