"""WebSocket client with auto-reconnect."""

import asyncio
import logging

import websockets

from .audio_player import play
from .config import (
    RECONNECT_DELAY_INITIAL,
    RECONNECT_DELAY_MAX,
    RECONNECT_DELAY_MULTIPLIER,
    WEBSOCKET_URL,
)

logger = logging.getLogger(__name__)


async def connect_and_listen():
    """Connect to WebSocket server and play received audio.

    Automatically reconnects with exponential backoff on connection loss.
    """
    delay = RECONNECT_DELAY_INITIAL

    while True:
        try:
            logger.info(f"Connecting to {WEBSOCKET_URL}...")

            async with websockets.connect(WEBSOCKET_URL) as websocket:
                logger.info("Connected to WebSocket server")
                delay = RECONNECT_DELAY_INITIAL  # Reset delay on successful connection

                async for message in websocket:
                    if isinstance(message, bytes):
                        logger.info(f"Received {len(message)} bytes of audio")
                        try:
                            # Play audio (blocking)
                            play(message)
                        except Exception as e:
                            logger.error(f"Playback error: {e}")
                    else:
                        logger.warning(f"Received non-binary message: {message[:50]}...")

        except websockets.ConnectionClosed as e:
            logger.warning(f"Connection closed: {e}")

        except ConnectionRefusedError:
            logger.warning(f"Connection refused, server may be down")

        except Exception as e:
            logger.error(f"WebSocket error: {e}")

        # Exponential backoff for reconnection
        logger.info(f"Reconnecting in {delay:.1f} seconds...")
        await asyncio.sleep(delay)
        delay = min(delay * RECONNECT_DELAY_MULTIPLIER, RECONNECT_DELAY_MAX)
