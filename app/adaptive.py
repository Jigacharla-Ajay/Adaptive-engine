"""
adaptive.py - 1D Adaptive Algorithm using Item Response Theory (IRT)

The core math:
  P(correct | ability, difficulty) = 1 / (1 + e^(-(ability - difficulty)))

  This is the 1-Parameter Logistic (1PL) IRT model.
  - If ability >> difficulty → P(correct) → 1.0  (easy question for this student)
  - If ability << difficulty → P(correct) → 0.0  (hard question for this student)
  - If ability == difficulty → P(correct) = 0.5  (50/50 chance)

Ability Update Rule:
  correct   → ability += lr * (1 - P)   bigger jump when question was surprisingly hard
  incorrect → ability -= lr * P         bigger drop when question was surprisingly easy
"""

import math
from typing import Optional
from bson import ObjectId
from app.database import questions_col


# ── Constants ──────────────────────────────────────────────────────────────────
LEARNING_RATE   = 0.3    # how fast ability updates per question
MAX_QUESTIONS   = 10     # test ends after this many questions
ABILITY_MIN     = -3.0   # floor for ability score
ABILITY_MAX     =  3.0   # ceiling for ability score
INITIAL_ABILITY =  0.0   # everyone starts at baseline


# ── Core IRT Functions ─────────────────────────────────────────────────────────
def probability_correct(ability: float, difficulty: float) -> float:
    """
    1PL IRT model — probability that a student with `ability`
    answers a question of `difficulty` correctly.
    """
    return 1.0 / (1.0 + math.exp(-(ability - difficulty)))


def update_ability(ability: float, difficulty: float, correct: bool) -> float:
    """
    Update student ability score using IRT-based gradient step.

    - correct=True  → ability increases (more if question was hard)
    - correct=False → ability decreases (more if question was easy)
    """
    p = probability_correct(ability, difficulty)

    if correct:
        new_ability = ability + LEARNING_RATE * (1 - p)
    else:
        new_ability = ability - LEARNING_RATE * p

    # Clamp to valid range
    new_ability = max(ABILITY_MIN, min(ABILITY_MAX, new_ability))
    return round(new_ability, 4)


def ability_to_difficulty(ability: float) -> float:
    """
    Convert internal ability score (-3 to 3) to
    question difficulty scale (0.1 to 1.0).
    """
    # Normalize from [-3, 3] → [0.1, 1.0]
    normalized = (ability - ABILITY_MIN) / (ABILITY_MAX - ABILITY_MIN)
    return round(0.1 + normalized * 0.9, 4)


# ── Question Selection ─────────────────────────────────────────────────────────
async def select_next_question(
    ability: float,
    answered_ids: list[str]
) -> Optional[dict]:
    """
    Select the question whose difficulty is closest to the
    student's current ability level (converted to 0.1-1.0 scale).
    Excludes already-answered questions.
    """
    target_difficulty = ability_to_difficulty(ability)

    # Convert answered string IDs to ObjectIds for MongoDB query
    excluded = [ObjectId(qid) for qid in answered_ids if qid]

    # Find closest question using aggregation pipeline
    pipeline = [
        {
            "$match": {
                "_id": {"$nin": excluded}
            }
        },
        {
            # Add a field = absolute distance from target difficulty
            "$addFields": {
                "diff_distance": {
                    "$abs": {"$subtract": ["$difficulty", target_difficulty]}
                }
            }
        },
        {"$sort": {"diff_distance": 1}},   # closest first
        {"$limit": 1}
    ]

    cursor = questions_col.aggregate(pipeline)
    results = await cursor.to_list(length=1)

    if not results:
        return None

    q = results[0]
    q["id"] = str(q["_id"])
    del q["_id"]
    return q
