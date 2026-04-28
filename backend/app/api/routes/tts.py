from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.models.schemas import TTSRequest
from app.services.tts_service import synthesize_speech

router = APIRouter(prefix="/voice", tags=["voice"])


@router.post(
    "/tts",
    responses={200: {"content": {"audio/mpeg": {}}}},
    response_class=Response,
)
def tts(req: TTSRequest) -> Response:
    try:
        audio_bytes = synthesize_speech(req.text, req.voice)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"TTS failed: {exc}")

    return Response(
        content=audio_bytes,
        media_type="audio/mpeg",
        headers={"Cache-Control": "no-store"},
    )
