from collections import defaultdict

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    AnswerAnalytics,
    CategoryBreakdown,
    DashboardRequest,
    DashboardResponse,
)
from app.services.analytics_service import answer_stats, count_filler_words

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/summary", response_model=DashboardResponse)
def summary(req: DashboardRequest) -> DashboardResponse:
    if not req.answers:
        raise HTTPException(status_code=400, detail="No answers provided.")

    per_answer: list[AnswerAnalytics] = []
    total_fillers = 0
    total_words = 0

    for a in req.answers:
        fillers = count_filler_words(a.answer)
        stats = answer_stats(a.answer)
        total_fillers += fillers["total"]
        total_words += stats["word_count"]
        per_answer.append(
            AnswerAnalytics(
                question_id=a.question_id,
                word_count=stats["word_count"],
                filler_count=fillers["total"],
                filler_breakdown=fillers["by_word"],
            )
        )

    scored = [a for a in req.answers if a.score is not None]
    scored_sims = [a.similarity for a in req.answers if a.similarity is not None]

    avg_score = sum(a.score for a in scored) / len(scored) if scored else 0.0
    avg_sim = sum(scored_sims) / len(scored_sims) if scored_sims else 0.0
    highest = max((a.score for a in scored), default=0.0)
    lowest = min((a.score for a in scored), default=0.0)

    by_cat: dict[str, list[float]] = defaultdict(list)
    for a in scored:
        by_cat[a.category].append(a.score)

    category_breakdown = [
        CategoryBreakdown(
            category=cat,
            average_score=round(sum(scores) / len(scores), 2),
            count=len(scores),
        )
        for cat, scores in sorted(by_cat.items())
    ]

    return DashboardResponse(
        total_answers=len(req.answers),
        average_score=round(avg_score, 2),
        average_similarity=round(avg_sim, 3),
        highest_score=round(highest, 2),
        lowest_score=round(lowest, 2),
        total_filler_words=total_fillers,
        total_words=total_words,
        category_breakdown=category_breakdown,
        per_answer=per_answer,
    )
