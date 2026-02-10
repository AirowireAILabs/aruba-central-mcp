"""Logging configuration for the Aruba Central MCP server.

CRITICAL: MCP protocol requires stdout for JSON-RPC only.
ALL logs must go to stderr to avoid protocol violations.
"""

import sys
from pathlib import Path
from loguru import logger

from config.settings import get_settings


def setup_logging() -> None:
    """Configure loguru logging for MCP protocol compliance.
    
    - Removes default handlers
    - Adds stderr handler with appropriate level
    - Filters noisy third-party libraries
    - Optionally enables file logging
    """
    settings = get_settings()

    # Remove default handlers
    logger.remove()

    # Add stderr handler (MCP protocol compliance - stdout is for JSON-RPC only)
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.log_level,
        colorize=True,
        filter=lambda record: _filter_noisy_libs(record, settings),
    )

    # Optional file logging
    if settings.aruba_central_file_logging:
        log_dir = Path.home() / ".hpe" / "mcp-logs" / "aruba-central"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "aruba-central-mcp.log"

        logger.add(
            str(log_file),
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=settings.aruba_central_log_level,
            rotation="10 MB",
            retention="7 days",
            compression="zip",
            filter=lambda record: _filter_noisy_libs(record, settings),
        )

    logger.info("Logging configured for Aruba Central MCP server")


def _filter_noisy_libs(record, settings) -> bool:
    """Filter out noisy third-party library logs."""
    noisy_libs = ["httpx", "httpcore", "urllib3", "asyncio"]
    
    # Always allow logs at ERROR level or higher
    if record["level"].no >= logger.level("ERROR").no:
        return True
    
    # Filter noisy libraries at lower levels
    for lib in noisy_libs:
        if record["name"].startswith(lib):
            return False
    
    return True
