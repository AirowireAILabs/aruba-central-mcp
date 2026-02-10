"""Get Clients tool - List connected clients from Aruba Central."""

from typing import Any, Dict, List

from tools.base import BaseTool


class GetClientsTool(BaseTool):
    """Tool to list connected clients from Aruba Central."""

    @property
    def name(self) -> str:
        """Tool name."""
        return "get_clients"

    @property
    def description(self) -> str:
        """Tool description."""
        return (
            "List connected wireless and wired clients from Aruba Central. "
            "Supports filtering by network and band."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        """Input schema for the tool."""
        return {
            "type": "object",
            "properties": {
                "network": {
                    "type": "string",
                    "description": "Filter by network/SSID name",
                },
                "band": {
                    "type": "string",
                    "description": "Filter by wireless band (2.4, 5, 6)",
                    "enum": ["2.4", "5", "6"],
                },
                "limit": {
                    "type": ["integer", "string"],
                    "description": "Maximum number of clients to return (default: 100)",
                    "default": 100,
                },
                "offset": {
                    "type": ["integer", "string"],
                    "description": "Offset for pagination (default: 0)",
                    "default": 0,
                },
            },
        }

    async def execute(self, arguments: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Execute the tool to get clients.
        
        Args:
            arguments: Tool arguments (network, band, limit, offset)
            
        Returns:
            List of connected clients
        """
        # Build query parameters
        params = {}
        
        if "network" in arguments:
            params["network"] = arguments["network"]
        if "band" in arguments:
            params["band"] = arguments["band"]
        
        # Handle pagination parameters (coerce to int for LLM compatibility)
        if "limit" in arguments:
            params["limit"] = self.coerce_string_to_int(arguments["limit"], "limit")
        else:
            params["limit"] = 100
            
        if "offset" in arguments:
            params["offset"] = self.coerce_string_to_int(arguments["offset"], "offset")
        else:
            params["offset"] = 0

        try:
            # Make API request
            response = await self.http_client.get(
                "/monitoring/v1/clients",
                params=params,
            )
            
            # Extract clients from response
            clients = response.get("clients", [])
            
            return self.format_success(
                clients,
                f"Retrieved {len(clients)} connected clients"
            )
            
        except ValueError as e:
            return self.format_validation_error(str(e))
        except Exception as e:
            return self.format_error(str(e), type(e).__name__)
