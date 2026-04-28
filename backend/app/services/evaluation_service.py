from app.services.embedding_service import text_similarity
from app.services.llm_service import chat_json
from app.utils.prompts import (
    EVALUATION_SYSTEM,
    IDEAL_ANSWER_SYSTEM,
    build_evaluation_prompt,
    build_ideal_answer_prompt,
)


def _generate_ideal_answer(question: str, resume_text: str) -> str:
    prompt = build_ideal_answer_prompt(question, resume_text)
    data = chat_json(IDEAL_ANSWER_SYSTEM, prompt, temperature=0.5)
    return str(data.get("ideal_answer", "")).strip()


def evaluate_answer(question: str, user_answer: str, resume_text: str) -> dict:
    """Run the full evaluation pipeline: ideal → similarity → LLM feedback."""
    ideal = _generate_ideal_answer(question, resume_text)
    similarity = text_similarity(user_answer, ideal)

    prompt = build_evaluation_prompt(question, user_answer, ideal, similarity)
    feedback = chat_json(EVALUATION_SYSTEM, prompt, temperature=0.3)

    return {
        "score": float(feedback.get("score", 0.0)),
        "similarity": round(similarity, 3),
        "strengths": list(feedback.get("strengths", [])),
        "improvements": list(feedback.get("improvements", [])),
        "summary": str(feedback.get("summary", "")),
        "ideal_answer_preview": ideal[:400],
    }
