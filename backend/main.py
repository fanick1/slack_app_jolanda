"""Backend entry point - starts WebSocket server and Slack handler."""

import asyncio
import logging
import signal
import sys

from .slack_handler import start_slack_handler
from .websocket_server import server as ws_server

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Start all backend services."""
    # Start WebSocket server
    await ws_server.start()

    # Start Slack handler (this blocks until shutdown)
    await start_slack_handler()


def handle_shutdown(sig, frame):
    """Handle shutdown signals gracefully."""
    logger.info(f"Received signal {sig}, shutting down...")
    sys.exit(0)


if __name__ == "__main__":
    # Register signal handlers
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    logger.info("Starting Jolanda backend...")

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutdown requested")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
