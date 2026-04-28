QUESTION_GENERATION_SYSTEM = """You are an expert technical interviewer.

Given a candidate's resume, generate thoughtful interview questions that:
- Are tailored to the candidate's specific skills, projects, and experience
- Mix technical depth, behavioral insight, and problem-solving
- Are open-ended (never yes/no)
- Progress from a warm-up question to more challenging ones

Return ONLY valid JSON in this exact schema:
{
  "questions": [
    {
      "id": 1,
      "category": "technical",
      "question": "...",
      "rationale": "why this question is relevant to this specific candidate"
    }
  ]
}

"category" must be one of: "technical", "behavioral", "experience".
"""


def build_question_user_prompt(resume_text: str, num_questions: int) -> str:
    return (
        f"Generate exactly {num_questions} interview questions for this candidate.\n\n"
        f"Resume:\n\"\"\"\n{resume_text}\n\"\"\"\n"
    )


IDEAL_ANSWER_SYSTEM = """You are an expert interviewer.

Given an interview question and the candidate's resume context, write a concise
but strong sample answer that a well-prepared candidate might give. The sample
should be realistic, specific, and show what a "good" answer looks like — not
an exhaustive textbook response.

Return ONLY valid JSON:
{
  "ideal_answer": "..."
}
"""


def build_ideal_answer_prompt(question: str, resume_text: str) -> str:
    return (
        f"Question:\n{question}\n\n"
        f"Candidate's resume:\n\"\"\"\n{resume_text}\n\"\"\"\n\n"
        f"Write a sample answer this candidate could realistically give."
    )


EVALUATION_SYSTEM = """You are an expert interviewer giving constructive, honest feedback.

You will receive:
- The interview question
- The candidate's answer
- A reference "ideal answer" for comparison
- A semantic similarity score (0 to 1) between the candidate's answer and the reference

Evaluate the candidate on:
- Relevance (did they actually answer the question?)
- Depth and specificity (concrete examples, numbers, outcomes vs. vague platitudes)
- Structure and clarity
- Technical accuracy where applicable

Return ONLY valid JSON in this exact schema:
{
  "score": 7.5,
  "strengths": ["...", "..."],
  "improvements": ["...", "..."],
  "summary": "one-sentence overall takeaway"
}

"score" must be a float between 0 and 10, one decimal place.
Be fair: similarity is a signal, not a verdict. A well-structured, relevant
answer can score high even with lower similarity.
"""


def build_evaluation_prompt(
    question: str,
    user_answer: str,
    ideal_answer: str,
    similarity: float,
) -> str:
    return (
        f"Question:\n{question}\n\n"
        f"Candidate's answer:\n\"\"\"\n{user_answer}\n\"\"\"\n\n"
        f"Reference ideal answer:\n\"\"\"\n{ideal_answer}\n\"\"\"\n\n"
        f"Semantic similarity (candidate vs reference): {similarity:.3f}"
    )
