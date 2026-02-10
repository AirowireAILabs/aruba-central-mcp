"""Get Access Points tool - List APs from Aruba Central."""

from typing import Any, Dict, List

from tools.base import BaseTool


class GetAccessPointsTool(BaseTool):
    """Tool to list access points from Aruba Central."""

    @property
    def name(self) -> str:
        """Tool name."""
        return "get_access_points"

    @property
    def description(self) -> str:
        """Tool description."""
        return (
            "List access points from Aruba Central. "
            "Supports filtering by group, label, site, and status."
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
                "label": {
                    "type": "string",
                    "description": "Filter by label name",
                },
                "site": {
                    "type": "string",
                    "description": "Filter by site name",
                },
                "status": {
                    "type": "string",
                    "description": "Filter by AP status (Up, Down)",
                    "enum": ["Up", "Down"],
                },
                "limit": {
                    "type": ["integer", "string"],
                    "description": "Maximum number of APs to return (default: 100)",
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
        """Execute the tool to get access points.
        
        Args:
            arguments: Tool arguments (group, label, site, status, limit, offset)
            
        Returns:
            List of access points
        """
        # Build query parameters
        params = {}
        
        if "group" in arguments:
            params["group"] = arguments["group"]
        if "label" in arguments:
            params["label"] = arguments["label"]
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
                "/monitoring/v2/aps",
                params=params,
            )
            
            # Extract APs from response
            aps = response.get("aps", [])
            
            return self.format_success(
                aps,
                f"Retrieved {len(aps)} access points"
            )
            
        except ValueError as e:
            return self.format_validation_error(str(e))
        except Exception as e:
            return self.format_error(str(e), type(e).__name__)
