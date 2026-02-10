"""Unit tests for settings module."""

import pytest
from pydantic import ValidationError

from config.settings import Settings, get_settings


def test_settings_with_env_vars(monkeypatch):
    """Test settings loading from environment variables."""
    monkeypatch.setenv("ARUBA_CENTRAL_CLIENT_ID", "test_id")
    monkeypatch.setenv("ARUBA_CENTRAL_CLIENT_SECRET", "test_secret")
    monkeypatch.setenv("ARUBA_CENTRAL_CUSTOMER_ID", "test_customer")

    settings = Settings()

    assert settings.aruba_central_client_id == "test_id"
    assert settings.aruba_central_client_secret == "test_secret"
    assert settings.aruba_central_customer_id == "test_customer"
    assert settings.aruba_central_base_url == "https://apigw-prod2.central.arubanetworks.com"


def test_settings_compatibility_properties(mock_settings):
    """Test compatibility property aliases."""
    assert mock_settings.client_id == mock_settings.aruba_central_client_id
    assert mock_settings.client_secret == mock_settings.aruba_central_client_secret
    assert mock_settings.workspace_id == mock_settings.aruba_central_customer_id


def test_settings_token_issuer_url(mock_settings):
    """Test token issuer URL construction."""
    expected_url = f"{mock_settings.aruba_central_base_url}/oauth2/token"
    assert mock_settings.token_issuer == expected_url


def test_settings_defaults():
    """Test default settings values."""
    # Create a fresh settings instance without env vars from autouse fixture
    import config.settings as settings_module

    settings_module._settings = None

    import os

    # Save current env vars
    saved_env = {
        "ARUBA_CENTRAL_CLIENT_ID": os.environ.get("ARUBA_CENTRAL_CLIENT_ID"),
        "ARUBA_CENTRAL_CLIENT_SECRET": os.environ.get("ARUBA_CENTRAL_CLIENT_SECRET"),
        "ARUBA_CENTRAL_CUSTOMER_ID": os.environ.get("ARUBA_CENTRAL_CUSTOMER_ID"),
        "LOG_LEVEL": os.environ.get("LOG_LEVEL"),
    }

    # Set minimal required env vars without LOG_LEVEL
    os.environ["ARUBA_CENTRAL_CLIENT_ID"] = "test_id"
    os.environ["ARUBA_CENTRAL_CLIENT_SECRET"] = "test_secret"
    os.environ["ARUBA_CENTRAL_CUSTOMER_ID"] = "test_customer"
    if "LOG_LEVEL" in os.environ:
        del os.environ["LOG_LEVEL"]

    settings = Settings()

    assert settings.mcp_tool_mode == "static"
    assert settings.log_level == "INFO"
    assert settings.http_timeout == 30
    assert settings.http_retries == 3
    assert settings.aruba_central_file_logging is False

    # Restore env vars
    for key, value in saved_env.items():
        if value is not None:
            os.environ[key] = value
        elif key in os.environ:
            del os.environ[key]


def test_settings_missing_required_fields():
    """Test that missing required fields raise validation error."""
    # Reset settings singleton
    import config.settings as settings_module

    settings_module._settings = None

    import os

    # Save current env vars
    saved_env = {
        "ARUBA_CENTRAL_CLIENT_ID": os.environ.get("ARUBA_CENTRAL_CLIENT_ID"),
        "ARUBA_CENTRAL_CLIENT_SECRET": os.environ.get("ARUBA_CENTRAL_CLIENT_SECRET"),
        "ARUBA_CENTRAL_CUSTOMER_ID": os.environ.get("ARUBA_CENTRAL_CUSTOMER_ID"),
    }

    # Clear required env vars
    for key in saved_env.keys():
        if key in os.environ:
            del os.environ[key]

    with pytest.raises(ValidationError):
        Settings()

    # Restore env vars
    for key, value in saved_env.items():
        if value is not None:
            os.environ[key] = value
