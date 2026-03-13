"""
models.py - Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ── Question ───────────────────────────────────────────────────────────────────
class QuestionOut(BaseModel):
    id: str
    text: str
    options: List[str]
    difficulty: float
    topic: str
    tags: List[str]


# ── Session ────────────────────────────────────────────────────────────────────
class SessionStart(BaseModel):
    user_id: str = Field(..., example="student_001")


class SessionOut(BaseModel):
    session_id: str
    user_id: str
    ability_score: float
    questions_answered: int
    completed: bool


# ── Answer Submission ──────────────────────────────────────────────────────────
class SubmitAnswer(BaseModel):
    session_id: str
    question_id: str
    selected_answer: str


class AnswerResult(BaseModel):
    correct: bool
    correct_answer: str
    old_ability: float
    new_ability: float
    questions_answered: int
    completed: bool
    message: str
