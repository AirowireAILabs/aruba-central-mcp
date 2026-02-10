"""Get Gateways tool - List gateways from Aruba Central."""

from typing import Any, Dict, List

from tools.base import BaseTool


class GetGatewaysTool(BaseTool):
    """Tool to list gateways from Aruba Central."""

    @property
    def name(self) -> str:
        """Tool name."""
        return "get_gateways"

    @property
    def description(self) -> str:
        """Tool description."""
        return (
            "List gateways from Aruba Central. "
            "Supports filtering by group and site."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        """Input schema for the tool."""
        return {
            "type": "object",
            "properties": {
                "group": {
                    "type": "string",
                    "description": "Filter by device group name",
                },
                "site": {
                    "type": "string",
                    "description": "Filter by site name",
                },
                "limit": {
                    "type": ["integer", "string"],
                    "description": "Maximum number of gateways to return (default: 100)",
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
        """Execute the tool to get gateways.
        
        Args:
            arguments: Tool arguments (group, site, limit, offset)
            
        Returns:
            List of gateways
        """
        # Build query parameters
        params = {}
        
        if "group" in arguments:
            params["group"] = arguments["group"]
        if "site" in arguments:
            params["site"] = arguments["site"]
        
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
                "/monitoring/v1/gateways",
                params=params,
            )
            
            # Extract gateways from response
            gateways = response.get("gateways", [])
            
            return self.format_success(
                gateways,
                f"Retrieved {len(gateways)} gateways"
            )
            
        except ValueError as e:
            return self.format_validation_error(str(e))
        except Exception as e:
            return self.format_error(str(e), type(e).__name__)
