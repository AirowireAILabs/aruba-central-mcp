"""Application factory with graceful shutdown handling."""

import asyncio
import signal
from typing import Optional

from mcp.server.stdio import stdio_server
from loguru import logger

from config.logging import setup_logging
from server.mcp_server import MCPServer


# Global flag for shutdown
_shutdown_requested = False


def _signal_handler(signum, frame):
    """Handle shutdown signals."""
    global _shutdown_requested
    signal_name = signal.Signals(signum).name
    logger.info(f"Received signal {signal_name}, initiating shutdown...")
    _shutdown_requested = True


async def run_server():
    """Run the MCP server with graceful shutdown.
    
    This function:
    1. Sets up signal handlers for SIGTERM/SIGINT
    2. Runs the MCP server via stdio transport
    3. Waits for either server completion or shutdown signal
    4. Performs cleanup in finally block
    """
    # Setup signal handlers
    signal.signal(signal.SIGTERM, _signal_handler)
    signal.signal(signal.SIGINT, _signal_handler)
    
    logger.info("Starting Aruba Central MCP server...")
    
    # Create MCP server instance
    mcp_server = MCPServer()
    
    try:
        # Create server task
        async with stdio_server() as (read_stream, write_stream):
            logger.info("MCP server initialized, waiting for requests...")
            
            # Run server
            server_task = asyncio.create_task(
                mcp_server.server.run(
                    read_stream,
                    write_stream,
                    mcp_server.server.create_initialization_options(),
                )
            )
            
            # Wait for either server completion or shutdown signal
            while not _shutdown_requested and not server_task.done():
                await asyncio.sleep(0.1)
            
            # If shutdown requested, cancel server task
            if _shutdown_requested and not server_task.done():
                logger.info("Cancelling server task...")
                server_task.cancel()
                try:
                    await server_task
                except asyncio.CancelledError:
                    logger.debug("Server task cancelled successfully")
            
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        raise
    
    finally:
        # Always perform cleanup
        logger.info("Performing cleanup...")
        await mcp_server.shutdown()
        logger.info("Server stopped")


def main():
    """Main entry point for the application.
    
    Sets up logging FIRST, then runs the async server.
    """
    # CRITICAL: Setup logging before any other imports/operations
    setup_logging()
    
    try:
        # Run the async server
        asyncio.run(run_server())
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
