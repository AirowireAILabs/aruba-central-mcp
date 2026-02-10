"""Get Device Health tool - Get AP health metrics from Aruba Central."""

from typing import Any, Dict, List

from tools.base import BaseTool


class GetDeviceHealthTool(BaseTool):
    """Tool to get AP health metrics from Aruba Central."""

    @property
    def name(self) -> str:
        """Tool name."""
        return "get_device_health"

    @property
    def description(self) -> str:
        """Tool description."""
        return (
            "Get access point health metrics from Aruba Central monitoring. "
            "Provides health scores and statistics for APs."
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
                    "description": "Maximum number of health records to return (default: 100)",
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
        """Execute the tool to get AP health metrics.
        
        Args:
            arguments: Tool arguments (group, site, limit, offset)
            
        Returns:
            List of AP health records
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
                "/monitoring/v1/ap_health",
                params=params,
            )
            
            # Extract health data from response
            health_data = response.get("ap_health", response.get("data", []))
            
            return self.format_success(
                health_data,
                f"Retrieved health metrics for {len(health_data)} APs"
            )
            
        except ValueError as e:
            return self.format_validation_error(str(e))
        except Exception as e:
            return self.format_error(str(e), type(e).__name__)
