"""Text-to-speech service using edge-tts."""

import io
import re
import logging
import edge_tts

from .config import TTS_VOICE
logger = logging.getLogger(__name__)

# Voice mappings: (language, gender) -> voice name
# See available voices: https://github.com/rany2/edge-tts#voices
VOICES = {
    # Czech
    ("cs", "female"): "cs-CZ-VlastaNeural",
    ("cs", "male"): "cs-CZ-AntoninNeural",
    # German
    ("de", "female"): "de-DE-KatjaNeural",
    ("de", "male"): "de-DE-ConradNeural",
    # British English
    ("en-GB", "female"): "en-GB-SoniaNeural",
    ("en-GB", "male"): "en-GB-RyanNeural",
    # US English
    ("en-US", "female"): "en-US-AriaNeural",
    ("en-US", "male"): "en-US-GuyNeural",
}

# Flag emoji to language code mapping
FLAG_TO_LANG = {
    ":flag-cz:": "cs",
    ":flag-de:": "de",
    ":de:": "de",
    ":flag-gb:": "en-GB",
    ":gb:": "en-GB",
    ":flag-us:": "en-US",
    ":us:": "en-US",
}

# Gender emoji patterns
FEMALE_PATTERN = re.compile(r":female[^:]*:|:woman[^:]*:|:girl[^:]*:")
MALE_PATTERN = re.compile(r":male[^:]*:|:man[^:]*:|:boy[^:]*:")

# Pattern to remove all emoji codes from text
EMOJI_PATTERN = re.compile(r":[a-z0-9_+-]+:")


def detect_voice(text: str) -> tuple[str, str]:
    """Detect voice from emoji flags and gender markers in text.

    Args:
        text: The input text potentially containing emoji codes.

    Returns:
        Tuple of (voice_name, cleaned_text) with emojis removed.
    """
    text_lower = text.lower()

    # Detect language from flag emoji
    lang = None
    for flag, language in FLAG_TO_LANG.items():
        if flag in text_lower:
            lang = language
            logger.info(f"Detected language '{lang}' from flag '{flag}'")
            break

    # Detect gender from emoji
    gender = "female"  # default
    if MALE_PATTERN.search(text_lower):
        gender = "male"
    elif FEMALE_PATTERN.search(text_lower):
        gender = "female"

    # Get voice for language/gender combo, or fall back to default
    if lang and (lang, gender) in VOICES:
        voice = VOICES[(lang, gender)]
    elif lang:
        # Try to find any voice for this language
        for (l, g), v in VOICES.items():
            if l == lang:
                voice = v
                break
        else:
            voice = TTS_VOICE
    else:
        voice = TTS_VOICE

    # Remove emoji codes from text
    clean_text = EMOJI_PATTERN.sub("", text).strip()
    # Collapse multiple spaces
    clean_text = re.sub(r"\s+", " ", clean_text)

    return voice, clean_text


async def synthesize(text: str, voice: str | None = None) -> bytes:
    """Convert text to MP3 audio bytes.

    If voice is not specified, auto-detects from emoji flags in the text.

    Args:
        text: The text to convert to speech (may contain emoji codes).
        voice: The voice to use. If None, auto-detect from text.

    Returns:
        MP3 audio data as bytes.
    """
    if voice is None:
        voice, text = detect_voice(text)

    communicate = edge_tts.Communicate(text, voice)
    audio_buffer = io.BytesIO()

    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_buffer.write(chunk["data"])

    return audio_buffer.getvalue()
