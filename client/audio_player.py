"""Audio playback using pygame.mixer."""

import io
import logging

import pygame

logger = logging.getLogger(__name__)

# Initialize pygame mixer
_initialized = False


def init():
    """Initialize the audio system."""
    global _initialized
    if _initialized:
        return

    pygame.mixer.init()
    _initialized = True
    logger.info("Audio player initialized")


def play(audio_data: bytes):
    """Play MP3 audio from bytes.

    Args:
        audio_data: MP3 audio data as bytes.
    """
    if not _initialized:
        init()

    try:
        # Load audio from bytes buffer
        audio_buffer = io.BytesIO(audio_data)
        pygame.mixer.music.load(audio_buffer, "mp3")
        pygame.mixer.music.play()

        # Wait for playback to complete
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)

        logger.info(f"Finished playing {len(audio_data)} bytes of audio")

    except Exception as e:
        logger.error(f"Failed to play audio: {e}")
        raise


def cleanup():
    """Clean up the audio system."""
    global _initialized
    if _initialized:
        pygame.mixer.quit()
        _initialized = False
        logger.info("Audio player cleaned up")
