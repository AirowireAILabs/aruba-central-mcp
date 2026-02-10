"""Pytest configuration and shared fixtures."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from auth.token_manager import TokenManager
from config.settings import Settings
from utils.http_client import ArubaCentralHttpClient


@pytest.fixture(autouse=True)
def mock_env_vars(monkeypatch):
    """Automatically mock environment variables for all tests."""
    monkeypatch.setenv("ARUBA_CENTRAL_CLIENT_ID", "test_client_id")
    monkeypatch.setenv("ARUBA_CENTRAL_CLIENT_SECRET", "test_client_secret")
    monkeypatch.setenv("ARUBA_CENTRAL_CUSTOMER_ID", "test_customer_id")
    monkeypatch.setenv("LOG_LEVEL", "ERROR")

    # Reset global settings before each test
    import config.settings as settings_module

    settings_module._settings = None


@pytest.fixture
def mock_settings():
    """Mock settings for testing."""
    settings = Settings(
        aruba_central_base_url="https://test.arubanetworks.com",
        aruba_central_client_id="test_client_id",
        aruba_central_client_secret="test_client_secret",
        aruba_central_customer_id="test_customer_id",
        mcp_tool_mode="static",
        log_level="ERROR",
        aruba_central_log_level="ERROR",
        aruba_central_file_logging=False,
        http_timeout=30,
        http_retries=3,
    )
    return settings


@pytest.fixture
def mock_token_manager():
    """Mock token manager for testing."""
    token_manager = TokenManager(test_mode=True)
    return token_manager


@pytest.fixture
def mock_http_client(mock_token_manager):
    """Mock HTTP client for testing."""
    client = ArubaCentralHttpClient(token_manager=mock_token_manager)

    # Mock the async client methods
    client._client = AsyncMock()

    return client


@pytest.fixture
async def mock_response():
    """Mock HTTP response factory."""

    def _create_response(data, status=200):
        mock_resp = AsyncMock()
        mock_resp.status_code = status
        mock_resp.json.return_value = data
        mock_resp.raise_for_status = MagicMock()
        return mock_resp

    return _create_response
