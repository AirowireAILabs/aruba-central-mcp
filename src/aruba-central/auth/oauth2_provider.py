"""OAuth2 provider for Aruba Central API authentication."""

import time
from typing import Dict, Optional
import httpx
from loguru import logger

from config.settings import get_settings


class OAuth2Provider:
    """OAuth2 client credentials flow provider with retry logic."""

    def __init__(self):
        """Initialize OAuth2 provider."""
        self.settings = get_settings()
        self._client: Optional[httpx.Client] = None

    @property
    def client(self) -> httpx.Client:
        """Get or create HTTP client for token requests."""
        if self._client is None:
            self._client = httpx.Client(
                timeout=self.settings.http_timeout,
                follow_redirects=True,
            )
        return self._client

    def get_access_token(self) -> Dict[str, any]:
        """Get access token using client credentials flow.
        
        Returns:
            Dict with 'access_token', 'token_type', and 'expires_in' keys
            
        Raises:
            httpx.HTTPError: If token request fails after retries
        """
        url = self.settings.token_issuer
        payload = {
            "grant_type": "client_credentials",
            "client_id": self.settings.client_id,
            "client_secret": self.settings.client_secret,
        }

        logger.debug(f"Requesting OAuth2 token from {url}")

        # Retry with exponential backoff for rate limiting (429)
        max_retries = self.settings.http_retries
        retry_delay = 1  # Start with 1 second

        for attempt in range(max_retries + 1):
            try:
                response = self.client.post(
                    url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                )
                
                if response.status_code == 429:
                    # Rate limited - retry with exponential backoff
                    if attempt < max_retries:
                        logger.warning(
                            f"Rate limited (429) on attempt {attempt + 1}/{max_retries + 1}. "
                            f"Retrying in {retry_delay}s..."
                        )
                        time.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                        continue
                    else:
                        logger.error("Rate limited (429) - max retries exceeded")
                        response.raise_for_status()

                response.raise_for_status()
                token_data = response.json()
                
                logger.info(
                    f"Successfully obtained OAuth2 token "
                    f"(expires in {token_data.get('expires_in', 0)}s)"
                )
                
                return token_data

            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error getting token: {e.response.status_code} - {e.response.text}")
                raise
            except httpx.RequestError as e:
                logger.error(f"Request error getting token: {e}")
                raise

        # Should not reach here, but just in case
        raise Exception("Failed to get access token after all retries")

    def close(self) -> None:
        """Close the HTTP client."""
        if self._client:
            self._client.close()
            self._client = None
