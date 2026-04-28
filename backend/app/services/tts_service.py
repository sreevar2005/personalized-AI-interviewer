from openai import OpenAI

from app.config import settings

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured in .env")
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def synthesize_speech(
    text: str,
    voice: str = "nova",
    model: str = "tts-1-hd",
) -> bytes:
    """Convert text to MP3 audio bytes via OpenAI TTS."""
    client = _get_client()
    response = client.audio.speech.create(
        model=model,
        voice=voice,
        input=text,
    )
    return response.read()
