def synthesize_speech(text: str, voice: str = "calm", language: str = "en-IN") -> dict:
    """Return metadata the frontend can use for spoken reminders."""

    return {
        "success": True,
        "voice": voice,
        "language": language,
        "message": "Browser or provider text-to-speech can speak this reminder.",
        "audio_reference": f"tts://generated/{voice}/{language}/{len(text)}",
        "text": text,
    }
