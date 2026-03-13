"""
routes/session.py - Session management endpoints
"""

from fastapi import APIRouter, HTTPException
from bson import ObjectId
from datetime import datetime

from app.database import sessions_col, questions_col
from app.models import SessionStart, SessionOut
from app.adaptive import select_next_question, INITIAL_ABILITY, MAX_QUESTIONS
from app.ai_insights import generate_study_plan

router = APIRouter(prefix="/session", tags=["Session"])


# ── POST /session/start ────────────────────────────────────────────────────────
@router.post("/start")
async def start_session(body: SessionStart):
    """
    Start a new test session for a student.
    Returns session_id and the first question.
    """
    session = {
        "user_id": body.user_id,
        "ability_score": INITIAL_ABILITY,
        "questions_answered": [],       # list of question IDs answered
        "correct_topics": [],           # topics answered correctly
        "missed_topics": [],            # topics answered incorrectly
        "max_difficulty_reached": 0.1,
        "correct_count": 0,
        "completed": False,
        "study_plan": None,
        "created_at": datetime.utcnow(),
    }

    result = await sessions_col.insert_one(session)
    session_id = str(result.inserted_id)

    # Get first question at baseline difficulty
    first_question = await select_next_question(INITIAL_ABILITY, [])

    if not first_question:
        raise HTTPException(status_code=404, detail="No questions found in database.")

    return {
        "session_id": session_id,
        "user_id": body.user_id,
        "ability_score": INITIAL_ABILITY,
        "questions_answered": 0,
        "completed": False,
        "next_question": first_question,
    }


# ── GET /session/{session_id}/result ──────────────────────────────────────────
@router.get("/{session_id}/result")
async def get_result(session_id: str):
    """
    Get final results + AI-generated study plan for a completed session.
    """
    session = await sessions_col.find_one({"_id": ObjectId(session_id)})

    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    if not session["completed"]:
        raise HTTPException(status_code=400, detail="Session not completed yet.")

    # Generate study plan if not already generated
    if not session.get("study_plan"):
        study_plan = await generate_study_plan(
            ability_score=session["ability_score"],
            topics_missed=session["missed_topics"],
            topics_correct=session["correct_topics"],
            max_difficulty_reached=session["max_difficulty_reached"],
            total_questions=len(session["questions_answered"]),
            correct_count=session["correct_count"],
        )
        await sessions_col.update_one(
            {"_id": ObjectId(session_id)},
            {"$set": {"study_plan": study_plan}}
        )
    else:
        study_plan = session["study_plan"]

    accuracy = round(
        (session["correct_count"] / len(session["questions_answered"])) * 100, 1
    )

    return {
        "session_id": session_id,
        "user_id": session["user_id"],
        "final_ability_score": session["ability_score"],
        "accuracy": f"{accuracy}%",
        "correct_count": session["correct_count"],
        "total_questions": len(session["questions_answered"]),
        "max_difficulty_reached": session["max_difficulty_reached"],
        "topics_correct": session["correct_topics"],
        "topics_missed": session["missed_topics"],
        "study_plan": study_plan,
    }
