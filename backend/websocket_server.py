"""WebSocket server for broadcasting audio to connected clients."""

import asyncio
import logging
from typing import Set

import websockets
from websockets.server import WebSocketServerProtocol

from .config import WEBSOCKET_HOST, WEBSOCKET_PORT

logger = logging.getLogger(__name__)


class WebSocketServer:
    """WebSocket server that broadcasts audio data to all connected clients."""

    def __init__(self):
        self.clients: Set[WebSocketServerProtocol] = set()
        self._server = None

    async def handler(self, websocket: WebSocketServerProtocol):
        """Handle a new WebSocket connection."""
        self.clients.add(websocket)
        client_addr = websocket.remote_address
        logger.info(f"Client connected: {client_addr} (total: {len(self.clients)})")

        try:
            # Keep connection alive, handle any incoming messages
            async for message in websocket:
                # Clients don't send data, but we handle it gracefully
                logger.debug(f"Received message from {client_addr}: {message[:50]}...")
        except websockets.ConnectionClosed:
            logger.info(f"Client disconnected: {client_addr}")
        finally:
            self.clients.discard(websocket)
            logger.info(f"Client removed: {client_addr} (total: {len(self.clients)})")

    async def broadcast(self, audio_data: bytes):
        """Send audio data to all connected clients."""
        if not self.clients:
            logger.warning("No clients connected, audio not sent")
            return

        logger.info(f"Broadcasting {len(audio_data)} bytes to {len(self.clients)} client(s)")

        # Send to all clients concurrently
        tasks = [client.send(audio_data) for client in self.clients]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Log any failures
        for client, result in zip(self.clients, results):
            if isinstance(result, Exception):
                logger.error(f"Failed to send to {client.remote_address}: {result}")

    async def start(self):
        """Start the WebSocket server."""
        self._server = await websockets.serve(
            self.handler,
            WEBSOCKET_HOST,
            WEBSOCKET_PORT,
        )
        logger.info(f"WebSocket server started on ws://{WEBSOCKET_HOST}:{WEBSOCKET_PORT}")
        return self._server

    async def stop(self):
        """Stop the WebSocket server."""
        if self._server:
            self._server.close()
            await self._server.wait_closed()
            logger.info("WebSocket server stopped")


# Global instance for use by other modules
server = WebSocketServer()
