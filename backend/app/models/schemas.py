from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ResumeUploadResponse(BaseModel):
    filename: str
    text_length: int
    text_preview: str
    extracted_text: str


class InterviewQuestion(BaseModel):
    id: int
    category: Literal["technical", "behavioral", "experience"]
    question: str
    rationale: str


class QuestionRequest(BaseModel):
    resume_text: str = Field(..., min_length=50)
    num_questions: int = Field(default=7, ge=3, le=15)


class QuestionResponse(BaseModel):
    questions: list[InterviewQuestion]


class EvaluateRequest(BaseModel):
    question: str = Field(..., min_length=5)
    user_answer: str = Field(..., min_length=1)
    resume_text: str = Field(..., min_length=50)


class EvaluationResult(BaseModel):
    score: float = Field(..., ge=0, le=10)
    similarity: float = Field(..., ge=0, le=1)
    strengths: list[str]
    improvements: list[str]
    summary: str
    ideal_answer_preview: str


class TranscriptionResponse(BaseModel):
    text: str
    filename: str


class AnswerInput(BaseModel):
    question_id: int
    category: str
    question: str
    answer: str
    score: float | None = None
    similarity: float | None = None


class DashboardRequest(BaseModel):
    answers: list[AnswerInput]


class AnswerAnalytics(BaseModel):
    question_id: int
    word_count: int
    filler_count: int
    filler_breakdown: dict[str, int]


class CategoryBreakdown(BaseModel):
    category: str
    average_score: float
    count: int


class DashboardResponse(BaseModel):
    total_answers: int
    average_score: float
    average_similarity: float
    highest_score: float
    lowest_score: float
    total_filler_words: int
    total_words: int
    category_breakdown: list[CategoryBreakdown]
    per_answer: list[AnswerAnalytics]


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=4000)
    voice: Literal["alloy", "echo", "fable", "onyx", "nova", "shimmer"] = "nova"
