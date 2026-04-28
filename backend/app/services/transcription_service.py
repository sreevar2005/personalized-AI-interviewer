import io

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


def transcribe_audio(audio_bytes: bytes, filename: str) -> str:
    """Send audio bytes to OpenAI Whisper and return the transcript."""
    client = _get_client()

    file_like = io.BytesIO(audio_bytes)
    file_like.name = filename or "audio.wav"

    response = client.audio.transcriptions.create(
        model="whisper-1",
        file=file_like,
    )
    return response.text.strip()
