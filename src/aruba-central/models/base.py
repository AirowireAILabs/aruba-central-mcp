"""Base model classes for the Aruba Central MCP server."""

from typing import Any, Dict, List
from pydantic import BaseModel, ConfigDict


class BaseResponse(BaseModel):
    """Base response model for API responses."""

    model_config = ConfigDict(extra="allow")


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    details: str | None = None


class SuccessResponse(BaseModel):
    """Success response model for tool results."""

    success: bool = True
    data: List[Dict[str, Any]] | Dict[str, Any]
    message: str | None = None
