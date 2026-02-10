"""Tool registry for dynamic and static tool discovery."""

import importlib
import inspect
from pathlib import Path
from typing import List, Type

from loguru import logger

from tools.base import BaseTool


def get_tools(mode: str = "static") -> List[Type[BaseTool]]:
    """Get all available tools based on mode.
    
    Args:
        mode: Registration mode - "static" or "dynamic"
        
    Returns:
        List of tool classes
    """
    if mode == "static":
        return _get_static_tools()
    elif mode == "dynamic":
        return _get_dynamic_tools()
    else:
        logger.warning(f"Unknown tool mode '{mode}', defaulting to static")
        return _get_static_tools()


def _get_static_tools() -> List[Type[BaseTool]]:
    """Get tools via explicit imports (static mode).
    
    Returns:
        List of tool classes
    """
    from tools.implementations.get_aps import GetAccessPointsTool
    from tools.implementations.get_switches import GetSwitchesTool
    from tools.implementations.get_gateways import GetGatewaysTool
    from tools.implementations.get_clients import GetClientsTool
    from tools.implementations.get_sites import GetSitesTool
    from tools.implementations.get_groups import GetGroupsTool
    from tools.implementations.get_alerts import GetAlertsTool
    from tools.implementations.get_networks import GetNetworksTool
    from tools.implementations.get_device_health import GetDeviceHealthTool

    tools = [
        GetAccessPointsTool,
        GetSwitchesTool,
        GetGatewaysTool,
        GetClientsTool,
        GetSitesTool,
        GetGroupsTool,
        GetAlertsTool,
        GetNetworksTool,
        GetDeviceHealthTool,
    ]

    logger.info(f"Registered {len(tools)} tools (static mode)")
    return tools


def _get_dynamic_tools() -> List[Type[BaseTool]]:
    """Get tools via dynamic discovery (dynamic mode).
    
    Returns:
        List of tool classes
    """
    return discover_tools()


def discover_tools() -> List[Type[BaseTool]]:
    """Dynamically discover all tool implementations.
    
    Scans the tools/implementations directory for tool classes.
    
    Returns:
        List of discovered tool classes
    """
    tools: List[Type[BaseTool]] = []
    
    # Get implementations directory path
    impl_dir = Path(__file__).parent / "implementations"
    
    if not impl_dir.exists():
        logger.warning(f"Implementations directory not found: {impl_dir}")
        return tools

    # Scan for Python files
    for file_path in impl_dir.glob("*.py"):
        if file_path.name.startswith("_"):
            continue  # Skip __init__.py and private files

        module_name = f"tools.implementations.{file_path.stem}"
        
        try:
            # Import module
            module = importlib.import_module(module_name)
            
            # Find tool classes
            for name, obj in inspect.getmembers(module, inspect.isclass):
                # Check if it's a BaseTool subclass (but not BaseTool itself)
                if (
                    issubclass(obj, BaseTool)
                    and obj is not BaseTool
                    and obj.__module__ == module_name
                ):
                    tools.append(obj)
                    logger.debug(f"Discovered tool: {name} from {module_name}")

        except Exception as e:
            logger.error(f"Failed to load module {module_name}: {e}")

    logger.info(f"Discovered {len(tools)} tools (dynamic mode)")
    return tools
