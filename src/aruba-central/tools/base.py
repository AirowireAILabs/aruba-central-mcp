"""Abstract base class for MCP tools."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, Dict, List

if TYPE_CHECKING:
    from utils.http_client import ArubaCentralHttpClient


class BaseTool(ABC):
    """Abstract base class for all MCP tools."""

    def __init__(self, http_client: "ArubaCentralHttpClient"):
        """Initialize tool with HTTP client.
        
        Args:
            http_client: ArubaCentralHttpClient instance for API calls
        """
        self.http_client = http_client

    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name (used for MCP tool registration)."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description (shown to LLM clients)."""
        pass

    @property
    @abstractmethod
    def input_schema(self) -> Dict[str, Any]:
        """JSON Schema for tool input parameters."""
        pass

    @abstractmethod
    async def execute(self, arguments: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Execute the tool with given arguments.
        
        Args:
            arguments: Tool arguments matching input_schema
            
        Returns:
            List of result dictionaries
            
        Raises:
            ValueError: For validation errors
            Exception: For other errors
        """
        pass

    @staticmethod
    def format_success(data: List[Dict[str, Any]], message: str = None) -> List[Dict[str, Any]]:
        """Format successful tool result.
        
        Args:
            data: Result data
            message: Optional success message
            
        Returns:
            Formatted result list
        """
        result = {
            "success": True,
            "data": data,
        }
        if message:
            result["message"] = message
        return [result]

    @staticmethod
    def format_error(error: str, details: str = None) -> List[Dict[str, Any]]:
        """Format error result.
        
        Args:
            error: Error message
            details: Optional error details
            
        Returns:
            Formatted error result list
        """
        result = {
            "success": False,
            "error": error,
        }
        if details:
            result["details"] = details
        return [result]

    @staticmethod
    def format_validation_error(error: str) -> List[Dict[str, Any]]:
        """Format validation error result.
        
        Args:
            error: Validation error message
            
        Returns:
            Formatted validation error result list
        """
        return BaseTool.format_error("Validation Error", error)

    @staticmethod
    def coerce_string_to_int(value: Any, param_name: str) -> int:
        """Coerce string or int to int (LLM client compatibility).
        
        Some LLM clients may send integers as strings in JSON.
        
        Args:
            value: Value to coerce (int or str)
            param_name: Parameter name (for error messages)
            
        Returns:
            Integer value
            
        Raises:
            ValueError: If value cannot be converted to int
        """
        if isinstance(value, int):
            return value
        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                raise ValueError(f"{param_name} must be a valid integer, got: {value}")
        raise ValueError(f"{param_name} must be an integer or string, got: {type(value).__name__}")
