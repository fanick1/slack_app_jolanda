"""Slack event handler using Bolt with Socket Mode."""

import asyncio
import logging
import re

from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
from slack_bolt.async_app import AsyncApp
from slack_sdk.web.async_client import AsyncWebClient

from .config import SLACK_APP_TOKEN, SLACK_BOT_TOKEN
from .tts_service import synthesize
from .websocket_server import server as ws_server

logger = logging.getLogger(__name__)

# Initialize Slack Bolt app
# For single-workspace apps, we use token_verification_enabled=False
# and rely on Socket Mode's built-in verification
app = AsyncApp(
    token=SLACK_BOT_TOKEN,
    token_verification_enabled=False,
)

# Cache for user names
_user_cache: dict[str, str] = {}


async def get_user_name(user_id: str) -> str:
    """Get user's display name from Slack API."""
    if user_id in _user_cache:
        return _user_cache[user_id]

    try:
        result = await app.client.users_info(user=user_id)
        if result["ok"]:
            user = result["user"]
            # Prefer display name, fall back to real name
            name = user.get("profile", {}).get("display_name") or user.get("real_name", "Someone")
            _user_cache[user_id] = name
            return name
    except Exception as e:
        logger.error(f"Failed to get user info for {user_id}: {e}")

    return "Someone"


@app.event("app_mention")
async def handle_mention(event, say):
    """Handle @mention events - convert mentioned text to speech."""
    text = event.get("text", "")
    user_id = event.get("user", "")

    # Remove the bot mention from the text
    # Matches <@U12345> or <@U12345|botname>
    clean_text = re.sub(r"<@[A-Z0-9]+(\|[^>]+)?>", "", text).strip()

    if not clean_text:
        logger.info("Empty message after removing mention, ignoring")
        return

    logger.info(f"Received mention from {user_id}: {clean_text}")

    try:
        # Convert to speech
        audio_data = await synthesize(clean_text)
        logger.info(f"Generated {len(audio_data)} bytes of audio")

        # Broadcast to all connected clients
        await ws_server.broadcast(audio_data)

        # Optional: acknowledge in Slack
        await say(f"🔊 Playing: \"{clean_text[:50]}{'...' if len(clean_text) > 50 else ''}\"")

    except Exception as e:
        logger.error(f"Failed to process mention: {e}")
        await say(f"Sorry, I couldn't convert that to speech: {e}")


@app.event("user_status_changed")
async def handle_presence_change(event):
    """Handle user presence changes - announce when users come online/offline."""
    user = event.get("user", {})
    user_id = user.get("id", "")
    presence = user.get("profile", {}).get("status_text", "")

    # This event structure may vary - check for presence field
    # In some cases it's in a different location
    if "presence" in event:
        presence_status = event["presence"]
    elif "presence" in user:
        presence_status = user["presence"]
    else:
        logger.debug(f"No presence info in event: {event}")
        return

    user_name = await get_user_name(user_id)
    status = "online" if presence_status == "active" else "away"

    announcement = f"{user_name} is now {status}"
    logger.info(f"Presence change: {announcement}")

    try:
        audio_data = await synthesize(announcement)
        await ws_server.broadcast(audio_data)
    except Exception as e:
        logger.error(f"Failed to announce presence change: {e}")


@app.event("message")
async def handle_message(event):
    """Handle direct messages to the bot."""
    # Only process DMs (no channel)
    channel_type = event.get("channel_type", "")
    if channel_type != "im":
        return

    text = event.get("text", "").strip()
    if not text:
        return

    logger.info(f"Received DM: {text}")

    try:
        audio_data = await synthesize(text)
        await ws_server.broadcast(audio_data)
    except Exception as e:
        logger.error(f"Failed to process DM: {e}")


async def start_slack_handler():
    """Start the Slack Socket Mode handler."""
    handler = AsyncSocketModeHandler(app, SLACK_APP_TOKEN)
    logger.info("Starting Slack Socket Mode handler...")
    await handler.start_async()
