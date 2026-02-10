"""Get Alerts tool - List alerts from Aruba Central."""

from typing import Any, Dict, List

from tools.base import BaseTool


class GetAlertsTool(BaseTool):
    """Tool to list alerts from Aruba Central."""

    @property
    def name(self) -> str:
        """Tool name."""
        return "get_alerts"

    @property
    def description(self) -> str:
        """Tool description."""
        return (
            "List alerts from Aruba Central. "
            "Supports filtering by severity level."
        )

    @property
    def input_schema(self) -> Dict[str, Any]:
        """Input schema for the tool."""
        return {
            "type": "object",
            "properties": {
                "severity": {
                    "type": "string",
                    "description": "Filter by alert severity",
                    "enum": ["critical", "major", "minor", "warning"],
                },
                "limit": {
                    "type": ["integer", "string"],
                    "description": "Maximum number of alerts to return (default: 100)",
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
        """Execute the tool to get alerts.
        
        Args:
            arguments: Tool arguments (severity, limit, offset)
            
        Returns:
            List of alerts
        """
        # Build query parameters
        params = {}
        
        if "severity" in arguments:
            params["severity"] = arguments["severity"]
        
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
                "/central/v1/alerts",
                params=params,
            )
            
            # Extract alerts from response
            alerts = response.get("alerts", [])
            
            return self.format_success(
                alerts,
                f"Retrieved {len(alerts)} alerts"
            )
            
        except ValueError as e:
            return self.format_validation_error(str(e))
        except Exception as e:
            return self.format_error(str(e), type(e).__name__)
