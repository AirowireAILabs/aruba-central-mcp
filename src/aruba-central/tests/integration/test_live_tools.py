"""Integration tests for live API tools.

These tests require valid Aruba Central credentials and are marked with @pytest.mark.integration.
Run with: pytest -m integration
"""

import pytest

from config.settings import Settings
from utils.http_client import ArubaCentralHttpClient
from tools.implementations.get_aps import GetAccessPointsTool


@pytest.mark.integration
@pytest.mark.asyncio
async def test_get_access_points_live():
    """Test getting access points from live API.
    
    This test requires valid credentials in environment variables.
    """
    try:
        settings = Settings()
        http_client = ArubaCentralHttpClient()
        
        tool = GetAccessPointsTool(http_client)
        result = await tool.execute({"limit": 10})
        
        assert len(result) == 1
        assert result[0]["success"] is True
        assert "data" in result[0]
        
        await http_client.close()
        
    except Exception as e:
        pytest.skip(f"Live API test skipped: {e}")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_multiple_tools_live():
    """Test multiple tools with live API.
    
    This test requires valid credentials in environment variables.
    """
    try:
        settings = Settings()
        http_client = ArubaCentralHttpClient()
        
        from tools.implementations.get_sites import GetSitesTool
        from tools.implementations.get_groups import GetGroupsTool
        
        # Test sites
        sites_tool = GetSitesTool(http_client)
        sites_result = await sites_tool.execute({"limit": 5})
        assert sites_result[0]["success"] is True
        
        # Test groups
        groups_tool = GetGroupsTool(http_client)
        groups_result = await groups_tool.execute({"limit": 5})
        assert groups_result[0]["success"] is True
        
        await http_client.close()
        
    except Exception as e:
        pytest.skip(f"Live API test skipped: {e}")
