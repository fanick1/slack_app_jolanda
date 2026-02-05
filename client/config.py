"""Client configuration loaded from environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load slack.env from the project root (for WEBSOCKET_* vars)
_env_path = Path(__file__).parent.parent / "slack.env"
load_dotenv(_env_path)

# WebSocket connection settings
WEBSOCKET_HOST = os.environ.get("WEBSOCKET_HOST", "localhost")
WEBSOCKET_PORT = int(os.environ.get("WEBSOCKET_PORT", "8765"))
WEBSOCKET_URL = os.environ.get("WEBSOCKET_URL", f"ws://{WEBSOCKET_HOST}:{WEBSOCKET_PORT}")

# Reconnection settings
RECONNECT_DELAY_INITIAL = float(os.environ.get("RECONNECT_DELAY_INITIAL", "1.0"))
RECONNECT_DELAY_MAX = float(os.environ.get("RECONNECT_DELAY_MAX", "60.0"))
RECONNECT_DELAY_MULTIPLIER = float(os.environ.get("RECONNECT_DELAY_MULTIPLIER", "2.0"))
