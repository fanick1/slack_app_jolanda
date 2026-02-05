"""Text-to-speech service using edge-tts."""

import io

import edge_tts

from .config import TTS_VOICE


async def synthesize(text: str, voice: str = TTS_VOICE) -> bytes:
    """Convert text to MP3 audio bytes.

    Args:
        text: The text to convert to speech.
        voice: The voice to use (default from config).

    Returns:
        MP3 audio data as bytes.
    """
    communicate = edge_tts.Communicate(text, voice)
    audio_buffer = io.BytesIO()

    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_buffer.write(chunk["data"])

    return audio_buffer.getvalue()
