from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.schemas import TranscriptionResponse
from app.services.transcription_service import transcribe_audio

router = APIRouter(prefix="/audio", tags=["audio"])

ALLOWED_AUDIO_EXTS = (
    ".wav", ".mp3", ".m4a", ".mp4", ".mpeg", ".mpga", ".ogg", ".oga", ".flac", ".webm",
)
MAX_AUDIO_MB = 25  # OpenAI Whisper limit


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe(file: UploadFile = File(...)) -> TranscriptionResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided.")

    if not file.filename.lower().endswith(ALLOWED_AUDIO_EXTS):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported audio format. Allowed: {ALLOWED_AUDIO_EXTS}",
        )

    contents = await file.read()
    if len(contents) > MAX_AUDIO_MB * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"Audio file exceeds {MAX_AUDIO_MB}MB limit.",
        )

    try:
        text = transcribe_audio(contents, file.filename)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Transcription failed: {exc}")

    if not text:
        raise HTTPException(status_code=422, detail="No speech detected in audio.")

    return TranscriptionResponse(text=text, filename=file.filename)
