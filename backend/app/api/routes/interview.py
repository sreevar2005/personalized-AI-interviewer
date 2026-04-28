from fastapi import APIRouter, HTTPException

from app.models.schemas import InterviewQuestion, QuestionRequest, QuestionResponse
from app.services.question_service import generate_questions

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/questions", response_model=QuestionResponse)
def create_questions(req: QuestionRequest) -> QuestionResponse:
    try:
        raw = generate_questions(req.resume_text, req.num_questions)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"LLM call failed: {exc}")

    try:
        questions = [InterviewQuestion(**q) for q in raw]
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"LLM returned invalid question format: {exc}",
        )

    if not questions:
        raise HTTPException(status_code=502, detail="LLM returned no questions.")

    return QuestionResponse(questions=questions)
