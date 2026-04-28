from fastapi import APIRouter, HTTPException

from app.models.schemas import EvaluateRequest, EvaluationResult
from app.services.evaluation_service import evaluate_answer

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/evaluate", response_model=EvaluationResult)
def evaluate(req: EvaluateRequest) -> EvaluationResult:
    try:
        result = evaluate_answer(req.question, req.user_answer, req.resume_text)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Evaluation failed: {exc}")

    try:
        return EvaluationResult(**result)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"LLM returned invalid evaluation format: {exc}",
        )
