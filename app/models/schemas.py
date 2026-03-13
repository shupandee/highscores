from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid


# ── Question ────────────────────────────────────────────────────────────────

class Question(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    options: List[str]           # ["A) ...", "B) ...", "C) ...", "D) ..."]
    correct_answer: str          # "A", "B", "C", or "D"
    difficulty: float            # 0.1 – 1.0
    topic: str                   # e.g. "Algebra", "Vocabulary"
    tags: List[str]


class QuestionOut(BaseModel):
    """Returned to the client — omits correct_answer."""
    id: str
    text: str
    options: List[str]
    difficulty: float
    topic: str
    tags: List[str]


# ── Session ──────────────────────────────────────────────────────────────────

class ResponseRecord(BaseModel):
    question_id: str
    topic: str
    difficulty: float
    is_correct: bool
    answered_at: datetime = Field(default_factory=datetime.utcnow)


class UserSession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_name: str
    ability_score: float = 0.5          # θ — starts at baseline
    current_difficulty: float = 0.5
    questions_answered: int = 0
    max_questions: int = 10
    responses: List[ResponseRecord] = []
    is_complete: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    study_plan: Optional[str] = None    # filled after session ends


# ── Request / Response schemas ────────────────────────────────────────────────

class StartSessionRequest(BaseModel):
    student_name: str
    max_questions: int = 10


class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    answer: str      # "A", "B", "C", or "D"


class SessionSummary(BaseModel):
    session_id: str
    student_name: str
    ability_score: float
    questions_answered: int
    is_complete: bool
    study_plan: Optional[str] = None
