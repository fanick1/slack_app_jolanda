"""Backend configuration loaded from environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load slack.env from the project root
_env_path = Path(__file__).parent.parent / "slack.env"
load_dotenv(_env_path)

# Slack credentials
SLACK_APP_TOKEN = os.environ.get("SLACK_APP_TOKEN", "")
SLACK_BOT_TOKEN = os.environ.get("SLACK_BOT_TOKEN", "")

# WebSocket server settings
WEBSOCKET_HOST = os.environ.get("WEBSOCKET_HOST", "0.0.0.0")
WEBSOCKET_PORT = int(os.environ.get("WEBSOCKET_PORT", "8765"))

# TTS settings
TTS_VOICE = os.environ.get("TTS_VOICE", "en-US-AriaNeural")
