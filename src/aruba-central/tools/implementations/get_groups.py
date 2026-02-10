"""Get Groups tool - List device groups from Aruba Central."""

from typing import Any, Dict, List

from tools.base import BaseTool


class GetGroupsTool(BaseTool):
    """Tool to list device groups from Aruba Central."""

    @property
    def name(self) -> str:
        """Tool name."""
        return "get_groups"

    @property
    def description(self) -> str:
        """Tool description."""
        return "List device groups from Aruba Central configuration."

    @property
    def input_schema(self) -> Dict[str, Any]:
        """Input schema for the tool."""
        return {
            "type": "object",
            "properties": {
                "limit": {
                    "type": ["integer", "string"],
                    "description": "Maximum number of groups to return (default: 100)",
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
        """Execute the tool to get device groups.
        
        Args:
            arguments: Tool arguments (limit, offset)
            
        Returns:
            List of device groups
        """
        # Build query parameters
        params = {}
        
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
                "/configuration/v2/groups",
                params=params,
            )
            
            # Extract groups from response
            groups = response.get("data", [])
            
            return self.format_success(
                groups,
                f"Retrieved {len(groups)} device groups"
            )
            
        except ValueError as e:
            return self.format_validation_error(str(e))
        except Exception as e:
            return self.format_error(str(e), type(e).__name__)
