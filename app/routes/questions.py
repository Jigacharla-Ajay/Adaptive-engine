"""
routes/questions.py - Question fetching and answer submission
"""

from fastapi import APIRouter, HTTPException
from bson import ObjectId

from app.database import sessions_col, questions_col
from app.models import SubmitAnswer, AnswerResult
from app.adaptive import (
    update_ability,
    select_next_question,
    MAX_QUESTIONS,
)

router = APIRouter(prefix="/questions", tags=["Questions"])


# ── GET /questions/next/{session_id} ──────────────────────────────────────────
@router.get("/next/{session_id}")
async def get_next_question(session_id: str):
    """
    Get the next adaptive question for the session.
    Question difficulty is chosen based on student's current ability score.
    """
    session = await sessions_col.find_one({"_id": ObjectId(session_id)})

    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    if session["completed"]:
        raise HTTPException(status_code=400, detail="Session already completed.")

    if len(session["questions_answered"]) >= MAX_QUESTIONS:
        raise HTTPException(status_code=400, detail="Max questions reached. Fetch results.")

    question = await select_next_question(
        ability=session["ability_score"],
        answered_ids=session["questions_answered"],
    )

    if not question:
        raise HTTPException(status_code=404, detail="No more questions available.")

    return {
        "session_id": session_id,
        "ability_score": session["ability_score"],
        "questions_answered": len(session["questions_answered"]),
        "questions_remaining": MAX_QUESTIONS - len(session["questions_answered"]),
        "question": question,
    }


# ── POST /questions/submit ─────────────────────────────────────────────────────
@router.post("/submit", response_model=AnswerResult)
async def submit_answer(body: SubmitAnswer):
    """
    Submit an answer for a question.
    - Checks correctness
    - Updates ability score using IRT
    - Selects next question difficulty
    - Marks session complete after MAX_QUESTIONS
    """
    # ── Fetch session ──────────────────────────────────────────────────────────
    session = await sessions_col.find_one({"_id": ObjectId(body.session_id)})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    if session["completed"]:
        raise HTTPException(status_code=400, detail="Session already completed.")

    # ── Fetch question ─────────────────────────────────────────────────────────
    question = await questions_col.find_one({"_id": ObjectId(body.question_id)})
    if not question:
        raise HTTPException(status_code=404, detail="Question not found.")

    # ── Check answer ───────────────────────────────────────────────────────────
    is_correct = body.selected_answer.strip() == question["correct_answer"].strip()
    old_ability = session["ability_score"]

    # ── Update ability using IRT ───────────────────────────────────────────────
    new_ability = update_ability(
        ability=old_ability,
        difficulty=question["difficulty"],
        correct=is_correct,
    )

    # ── Track topics ───────────────────────────────────────────────────────────
    topic = question["topic"]
    correct_topics = session["correct_topics"]
    missed_topics  = session["missed_topics"]

    if is_correct:
        if topic not in correct_topics:
            correct_topics.append(topic)
    else:
        if topic not in missed_topics:
            missed_topics.append(topic)

    # ── Update max difficulty reached ──────────────────────────────────────────
    max_diff = max(session["max_difficulty_reached"], question["difficulty"])

    # ── Update questions answered list ─────────────────────────────────────────
    answered = session["questions_answered"] + [body.question_id]
    correct_count = session["correct_count"] + (1 if is_correct else 0)

    # ── Check if test is complete ──────────────────────────────────────────────
    completed = len(answered) >= MAX_QUESTIONS

    # ── Persist updates to MongoDB ─────────────────────────────────────────────
    await sessions_col.update_one(
        {"_id": ObjectId(body.session_id)},
        {
            "$set": {
                "ability_score": new_ability,
                "questions_answered": answered,
                "correct_topics": correct_topics,
                "missed_topics": missed_topics,
                "max_difficulty_reached": max_diff,
                "correct_count": correct_count,
                "completed": completed,
            }
        },
    )

    # ── Build response ─────────────────────────────────────────────────────────
    if completed:
        message = f"Test complete! Visit GET /session/{body.session_id}/result for your study plan."
    else:
        remaining = MAX_QUESTIONS - len(answered)
        message = f"{'Correct! ✅' if is_correct else 'Incorrect ❌'} {remaining} questions remaining."

    return AnswerResult(
        correct=is_correct,
        correct_answer=question["correct_answer"],
        old_ability=old_ability,
        new_ability=new_ability,
        questions_answered=len(answered),
        completed=completed,
        message=message,
    )
