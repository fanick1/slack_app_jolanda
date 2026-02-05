"""Client entry point - connects to backend and plays audio."""

import asyncio
import logging
import signal
import sys

from .audio_player import cleanup, init
from .websocket_client import connect_and_listen

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def handle_shutdown(sig, frame):
    """Handle shutdown signals gracefully."""
    logger.info(f"Received signal {sig}, shutting down...")
    cleanup()
    sys.exit(0)


async def main():
    """Start the client."""
    # Initialize audio system
    init()

    # Connect and listen for audio
    await connect_and_listen()


if __name__ == "__main__":
    # Register signal handlers
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    logger.info("Starting Jolanda client...")

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutdown requested")
    finally:
        cleanup()
