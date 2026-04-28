from app.services.llm_service import chat_json
from app.utils.prompts import QUESTION_GENERATION_SYSTEM, build_question_user_prompt


def generate_questions(resume_text: str, num_questions: int = 7) -> list[dict]:
    """Ask the LLM for personalized interview questions based on a resume."""
    user_prompt = build_question_user_prompt(resume_text, num_questions)
    data = chat_json(QUESTION_GENERATION_SYSTEM, user_prompt)
    return data.get("questions", [])
