from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import settings
from app.models.schemas import ResumeUploadResponse
from app.services.pdf_parser import extract_text_from_pdf

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)) -> ResumeUploadResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    contents = await file.read()

    max_bytes = settings.max_pdf_size_mb * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds {settings.max_pdf_size_mb}MB limit.",
        )

    try:
        text = extract_text_from_pdf(contents)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"PDF parsing failed: {exc}")

    if not text:
        raise HTTPException(status_code=422, detail="No text could be extracted.")

    return ResumeUploadResponse(
        filename=file.filename,
        text_length=len(text),
        text_preview=text[:300],
        extracted_text=text,
    )
