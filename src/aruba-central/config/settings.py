"""Configuration settings for the Aruba Central MCP server."""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings for the Aruba Central MCP server loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Aruba Central API settings
    aruba_central_base_url: str = Field(
        default="https://apigw-prod2.central.arubanetworks.com",
        description="Base URL for Aruba Central API",
    )
    aruba_central_client_id: str = Field(
        ...,
        description="OAuth2 client ID for Aruba Central API",
    )
    aruba_central_client_secret: str = Field(
        ...,
        description="OAuth2 client secret for Aruba Central API",
    )
    aruba_central_customer_id: str = Field(
        ...,
        description="Customer ID for Aruba Central API",
    )

    # MCP settings
    mcp_tool_mode: str = Field(
        default="static",
        description="Tool registration mode: 'static' or 'dynamic'",
    )

    # Logging settings
    log_level: str = Field(
        default="INFO",
        description="Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )
    aruba_central_log_level: str = Field(
        default="ERROR",
        description="Log level for Aruba Central specific logs",
    )
    aruba_central_file_logging: bool = Field(
        default=False,
        description="Enable file logging to ~/.hpe/mcp-logs/aruba-central/",
    )

    # HTTP settings
    http_timeout: int = Field(
        default=30,
        description="HTTP request timeout in seconds",
    )
    http_retries: int = Field(
        default=3,
        description="Number of HTTP request retries",
    )

    # Compatibility properties for gl-mcp pattern
    @property
    def client_id(self) -> str:
        """Alias for aruba_central_client_id."""
        return self.aruba_central_client_id

    @property
    def client_secret(self) -> str:
        """Alias for aruba_central_client_secret."""
        return self.aruba_central_client_secret

    @property
    def workspace_id(self) -> str:
        """Alias for aruba_central_customer_id (workspace compatibility)."""
        return self.aruba_central_customer_id

    @property
    def token_issuer(self) -> str:
        """OAuth2 token issuer URL."""
        return f"{self.aruba_central_base_url}/oauth2/token"


# Global settings instance (lazy initialization)
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create the global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


class SettingsProxy:
    """Proxy for lazy settings access."""

    def __getattr__(self, name: str):
        """Lazily load settings on attribute access."""
        return getattr(get_settings(), name)


# Global settings proxy
settings = SettingsProxy()
