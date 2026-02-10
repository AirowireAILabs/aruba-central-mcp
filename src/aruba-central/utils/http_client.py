"""Async HTTP client for Aruba Central API with authentication integration."""

from typing import Any, Dict, Optional
import httpx
from loguru import logger

from auth.token_manager import TokenManager
from config.settings import get_settings
from _version import USER_AGENT


class ArubaCentralHttpClient:
    """Async HTTP client for Aruba Central API with auto-authentication."""

    def __init__(self, token_manager: Optional[TokenManager] = None):
        """Initialize HTTP client.
        
        Args:
            token_manager: TokenManager instance (creates new one if not provided)
        """
        self.settings = get_settings()
        self.token_manager = token_manager or TokenManager()
        self._client: Optional[httpx.AsyncClient] = None

    @property
    def client(self) -> httpx.AsyncClient:
        """Get or create async HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.settings.aruba_central_base_url,
                timeout=self.settings.http_timeout,
                limits=httpx.Limits(max_keepalive_connections=10, max_connections=100),
                follow_redirects=True,
            )
        return self._client

    def _get_headers(self, additional_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """Build request headers with authentication and defaults.
        
        Args:
            additional_headers: Optional headers to merge
            
        Returns:
            Complete headers dict
        """
        headers = self.token_manager.get_auth_headers()
        headers["Accept"] = "application/json"
        headers["User-Agent"] = USER_AGENT
        
        if additional_headers:
            headers.update(additional_headers)
        
        return headers

    async def get(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Execute GET request.
        
        Args:
            url: URL path (relative to base_url)
            params: Query parameters
            headers: Additional headers
            
        Returns:
            Response JSON as dict
            
        Raises:
            httpx.HTTPError: If request fails
        """
        logger.debug(f"GET {url} with params={params}")
        
        response = await self.client.get(
            url,
            params=params,
            headers=self._get_headers(headers),
        )
        
        response.raise_for_status()
        return response.json()

    async def post(
        self,
        url: str,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Execute POST request.
        
        Args:
            url: URL path (relative to base_url)
            json: Request body as JSON
            headers: Additional headers
            
        Returns:
            Response JSON as dict
            
        Raises:
            httpx.HTTPError: If request fails
        """
        logger.debug(f"POST {url}")
        
        response = await self.client.post(
            url,
            json=json,
            headers=self._get_headers(headers),
        )
        
        response.raise_for_status()
        return response.json()

    async def put(
        self,
        url: str,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Execute PUT request.
        
        Args:
            url: URL path (relative to base_url)
            json: Request body as JSON
            headers: Additional headers
            
        Returns:
            Response JSON as dict
            
        Raises:
            httpx.HTTPError: If request fails
        """
        logger.debug(f"PUT {url}")
        
        response = await self.client.put(
            url,
            json=json,
            headers=self._get_headers(headers),
        )
        
        response.raise_for_status()
        return response.json()

    async def delete(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Execute DELETE request.
        
        Args:
            url: URL path (relative to base_url)
            headers: Additional headers
            
        Returns:
            Response JSON as dict
            
        Raises:
            httpx.HTTPError: If request fails
        """
        logger.debug(f"DELETE {url}")
        
        response = await self.client.delete(
            url,
            headers=self._get_headers(headers),
        )
        
        response.raise_for_status()
        return response.json()

    async def close(self) -> None:
        """Close the HTTP client and clean up resources."""
        if self._client:
            await self._client.aclose()
            self._client = None
        
        if self.token_manager:
            self.token_manager.close()

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()


# Global HTTP client instance (lazy initialization)
_http_client: Optional[ArubaCentralHttpClient] = None


def get_http_client() -> ArubaCentralHttpClient:
    """Get or create the global HTTP client instance."""
    global _http_client
    if _http_client is None:
        _http_client = ArubaCentralHttpClient()
    return _http_client
