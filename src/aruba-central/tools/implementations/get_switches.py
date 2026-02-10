"""Get Switches tool - List switches from Aruba Central."""

from typing import Any, Dict, List

from tools.base import BaseTool


class GetSwitchesTool(BaseTool):
    """Tool to list switches from Aruba Central."""

    @property
    def name(self) -> str:
        """Tool name."""
        return "get_switches"

    @property
    def description(self) -> str:
        """Tool description."""
        return (
            "List switches from Aruba Central. "
            "Supports filtering by group, site, and status."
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
                "status": {
                    "type": "string",
                    "description": "Filter by switch status (Up, Down)",
                    "enum": ["Up", "Down"],
                },
                "limit": {
                    "type": ["integer", "string"],
                    "description": "Maximum number of switches to return (default: 100)",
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
        """Execute the tool to get switches.
        
        Args:
            arguments: Tool arguments (group, site, status, limit, offset)
            
        Returns:
            List of switches
        """
        # Build query parameters
        params = {}
        
        if "group" in arguments:
            params["group"] = arguments["group"]
        if "site" in arguments:
            params["site"] = arguments["site"]
        if "status" in arguments:
            params["status"] = arguments["status"]
        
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
                "/monitoring/v1/switches",
                params=params,
            )
            
            # Extract switches from response
            switches = response.get("switches", [])
            
            return self.format_success(
                switches,
                f"Retrieved {len(switches)} switches"
            )
            
        except ValueError as e:
            return self.format_validation_error(str(e))
        except Exception as e:
            return self.format_error(str(e), type(e).__name__)
