"""Token manager for OAuth2 token lifecycle management."""

import time
from typing import Dict, Optional
from loguru import logger

from auth.oauth2_provider import OAuth2Provider


class TokenManager:
    """Manages OAuth2 token lifecycle with caching, refresh, and expiry handling."""

    # Buffer before token expiry to trigger refresh (5 minutes)
    EXPIRY_BUFFER_SECONDS = 300

    def __init__(self, test_mode: bool = False):
        """Initialize token manager.
        
        Args:
            test_mode: If True, uses a test token instead of real OAuth2
        """
        self.test_mode = test_mode
        self.oauth2_provider = OAuth2Provider() if not test_mode else None
        
        # Token state
        self._access_token: Optional[str] = None
        self._token_type: str = "Bearer"
        self._expires_at: float = 0  # Unix timestamp

    @property
    def is_token_valid(self) -> bool:
        """Check if current token is valid (exists and not expired)."""
        if not self._access_token:
            return False
        
        # Check if token will expire soon (within buffer time)
        current_time = time.time()
        return current_time < (self._expires_at - self.EXPIRY_BUFFER_SECONDS)

    def _refresh_token(self) -> None:
        """Refresh the access token."""
        if self.test_mode:
            # Test mode - use fake token
            self._access_token = "test_token_12345"
            self._token_type = "Bearer"
            self._expires_at = time.time() + 3600  # 1 hour from now
            logger.debug("Using test token (test mode enabled)")
            return

        logger.debug("Refreshing access token...")
        token_data = self.oauth2_provider.get_access_token()
        
        self._access_token = token_data["access_token"]
        self._token_type = token_data.get("token_type", "Bearer")
        
        # Calculate expiry time (Unix timestamp)
        expires_in = token_data.get("expires_in", 3600)
        self._expires_at = time.time() + expires_in
        
        logger.info(f"Token refreshed successfully (expires in {expires_in}s)")

    def get_auth_headers(self) -> Dict[str, str]:
        """Get authentication headers with valid token.
        
        Lazily initializes token on first call and refreshes if expired.
        
        Returns:
            Dict with Authorization and Content-Type headers
        """
        # Lazy initialization or refresh if needed
        if not self.is_token_valid:
            self._refresh_token()

        return {
            "Authorization": f"{self._token_type} {self._access_token}",
            "Content-Type": "application/json",
        }

    def close(self) -> None:
        """Clean up resources."""
        if self.oauth2_provider:
            self.oauth2_provider.close()
