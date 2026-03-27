from pathlib import Path

from utils.constants import MEDICATION_CONFIRMATION_MAP
from utils.helpers import safe_lower


def transcribe_audio(file_path: str, provider: str = "demo") -> dict:
    """Return a placeholder transcript or a local-file acknowledgement."""

    audio_file = Path(file_path)
    if not audio_file.exists():
        return {"success": False, "message": "Audio file not found.", "text": "", "provider": provider}

    return {
        "success": True,
        "message": f"{provider} transcription is running in placeholder mode.",
        "text": f"Transcribed content from {audio_file.name}",
        "provider": provider,
    }


def normalize_transcript(text: str) -> str:
    """Normalize voice text for medication confirmation parsing."""

    return safe_lower(text).replace(".", "").replace("!", "").replace("?", "")


def detect_confirmation_intent(text: str) -> str | None:
    """Interpret yes or no style medication replies in English or Hindi."""

    normalized = normalize_transcript(text)
    if normalized in MEDICATION_CONFIRMATION_MAP:
        return MEDICATION_CONFIRMATION_MAP[normalized]

    for phrase, mapped_status in MEDICATION_CONFIRMATION_MAP.items():
        if phrase in normalized:
            return mapped_status
    return None
