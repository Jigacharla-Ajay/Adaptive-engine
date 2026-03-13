"""
seed_data.py - Seeds 20 GRE-style questions into MongoDB Atlas
Run this ONCE to populate your database.
"""

import os
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

# ── Connect ────────────────────────────────────────────────────────────────────
client = MongoClient(MONGO_URI)
db = client["adaptive_engine"]
questions_col = db["questions"]
sessions_col  = db["user_sessions"]

# ── 20 GRE-Style Questions (difficulty: 0.1 → 1.0) ────────────────────────────
questions = [

    # ── ALGEBRA (Easy → Hard) ──────────────────────────────────────────────────
    {
        "text": "Solve for x: 2x + 3 = 7",
        "options": ["1", "2", "3", "4"],
        "correct_answer": "2",
        "difficulty": 0.1,
        "topic": "Algebra",
        "tags": ["linear equations", "GRE Quant", "easy"],
    },
    {
        "text": "If 3x - 5 = 16, what is the value of x?",
        "options": ["5", "6", "7", "8"],
        "correct_answer": "7",
        "difficulty": 0.2,
        "topic": "Algebra",
        "tags": ["linear equations", "GRE Quant"],
    },
    {
        "text": "What is the solution set of |2x - 4| = 6?",
        "options": ["x=5 or x=-1", "x=5 or x=1", "x=4 or x=-1", "x=3 or x=-1"],
        "correct_answer": "x=5 or x=-1",
        "difficulty": 0.45,
        "topic": "Algebra",
        "tags": ["absolute value", "GRE Quant"],
    },
    {
        "text": "If f(x) = x² - 4x + 4, for what value of x does f(x) = 0?",
        "options": ["x=0", "x=2", "x=-2", "x=4"],
        "correct_answer": "x=2",
        "difficulty": 0.55,
        "topic": "Algebra",
        "tags": ["quadratic", "GRE Quant", "factoring"],
    },
    {
        "text": "If x² - 5x + 6 = 0, what are the roots?",
        "options": ["2 and 3", "1 and 6", "-2 and -3", "2 and -3"],
        "correct_answer": "2 and 3",
        "difficulty": 0.65,
        "topic": "Algebra",
        "tags": ["quadratic", "GRE Quant"],
    },

    # ── GEOMETRY (Easy → Hard) ─────────────────────────────────────────────────
    {
        "text": "What is the area of a rectangle with length 8 and width 5?",
        "options": ["13", "26", "40", "45"],
        "correct_answer": "40",
        "difficulty": 0.1,
        "topic": "Geometry",
        "tags": ["area", "rectangle", "GRE Quant", "easy"],
    },
    {
        "text": "A circle has radius 7. What is its circumference? (Use π ≈ 3.14)",
        "options": ["21.98", "43.96", "153.86", "49"],
        "correct_answer": "43.96",
        "difficulty": 0.3,
        "topic": "Geometry",
        "tags": ["circle", "circumference", "GRE Quant"],
    },
    {
        "text": "In a right triangle, the two legs are 6 and 8. What is the hypotenuse?",
        "options": ["10", "12", "14", "9"],
        "correct_answer": "10",
        "difficulty": 0.35,
        "topic": "Geometry",
        "tags": ["Pythagorean theorem", "right triangle", "GRE Quant"],
    },
    {
        "text": "A triangle has angles in ratio 1:2:3. What is the largest angle?",
        "options": ["30°", "60°", "90°", "120°"],
        "correct_answer": "90°",
        "difficulty": 0.5,
        "topic": "Geometry",
        "tags": ["angles", "triangle", "GRE Quant"],
    },
    {
        "text": "Two parallel lines are cut by a transversal. If one co-interior angle is 65°, what is the other?",
        "options": ["65°", "115°", "25°", "90°"],
        "correct_answer": "115°",
        "difficulty": 0.7,
        "topic": "Geometry",
        "tags": ["parallel lines", "transversal", "GRE Quant"],
    },

    # ── VOCABULARY (Easy → Hard) ───────────────────────────────────────────────
    {
        "text": "Which word is closest in meaning to 'HAPPY'?",
        "options": ["Sad", "Joyful", "Angry", "Tired"],
        "correct_answer": "Joyful",
        "difficulty": 0.1,
        "topic": "Vocabulary",
        "tags": ["synonyms", "GRE Verbal", "easy"],
    },
    {
        "text": "Which word is the best antonym for 'BENEVOLENT'?",
        "options": ["Kind", "Generous", "Malevolent", "Cheerful"],
        "correct_answer": "Malevolent",
        "difficulty": 0.4,
        "topic": "Vocabulary",
        "tags": ["antonyms", "GRE Verbal"],
    },
    {
        "text": "The word 'EPHEMERAL' most nearly means:",
        "options": ["Eternal", "Short-lived", "Powerful", "Ancient"],
        "correct_answer": "Short-lived",
        "difficulty": 0.6,
        "topic": "Vocabulary",
        "tags": ["synonyms", "GRE Verbal", "advanced"],
    },
    {
        "text": "Choose the word most similar in meaning to 'LOQUACIOUS':",
        "options": ["Quiet", "Talkative", "Lazy", "Arrogant"],
        "correct_answer": "Talkative",
        "difficulty": 0.65,
        "topic": "Vocabulary",
        "tags": ["synonyms", "GRE Verbal"],
    },
    {
        "text": "The word 'OBFUSCATE' most nearly means:",
        "options": ["Clarify", "Confuse", "Illuminate", "Simplify"],
        "correct_answer": "Confuse",
        "difficulty": 0.85,
        "topic": "Vocabulary",
        "tags": ["synonyms", "GRE Verbal", "hard"],
    },

    # ── READING COMPREHENSION / LOGIC (Medium → Hard) ──────────────────────────
    {
        "text": "If all Bloops are Razzles, and all Razzles are Lazzles, which must be true?",
        "options": [
            "All Lazzles are Bloops",
            "All Bloops are Lazzles",
            "No Bloops are Lazzles",
            "Some Razzles are not Lazzles",
        ],
        "correct_answer": "All Bloops are Lazzles",
        "difficulty": 0.45,
        "topic": "Logic",
        "tags": ["syllogism", "GRE Verbal", "reasoning"],
    },
    {
        "text": "A store sells apples for $0.50 each and oranges for $0.75 each. If Maya spends exactly $5.00 buying 8 fruits, how many apples did she buy?",
        "options": ["2", "4", "6", "8"],
        "correct_answer": "4",
        "difficulty": 0.6,
        "topic": "Word Problems",
        "tags": ["systems of equations", "GRE Quant"],
    },
    {
        "text": "A train travels 300 km in 4 hours. At the same speed, how long will it take to travel 525 km?",
        "options": ["6 hours", "6.5 hours", "7 hours", "7.5 hours"],
        "correct_answer": "7 hours",
        "difficulty": 0.55,
        "topic": "Word Problems",
        "tags": ["speed distance time", "GRE Quant"],
    },
    {
        "text": "If the average (arithmetic mean) of 5 numbers is 12, and four of the numbers are 8, 14, 10, and 16, what is the fifth number?",
        "options": ["10", "12", "14", "16"],
        "correct_answer": "12",
        "difficulty": 0.75,
        "topic": "Statistics",
        "tags": ["mean", "GRE Quant", "average"],
    },
    {
        "text": "Column A: (x+y)²  |  Column B: x² + y²  — Assuming x≠0 and y≠0, which is greater?",
        "options": [
            "Column A is greater",
            "Column B is greater",
            "They are equal",
            "Cannot be determined",
        ],
        "correct_answer": "Column A is greater",
        "difficulty": 0.9,
        "topic": "Algebra",
        "tags": ["quantitative comparison", "GRE Quant", "hard"],
    },
]

# ── Insert into MongoDB ────────────────────────────────────────────────────────
def seed():
    # Clear old data to avoid duplicates on re-run
    questions_col.delete_many({})
    sessions_col.delete_many({})

    result = questions_col.insert_many(questions)
    print(f"✅ Inserted {len(result.inserted_ids)} questions into 'questions' collection.")

    # Create indexes for fast querying
    questions_col.create_index("difficulty")
    questions_col.create_index("topic")
    print("✅ Indexes created on 'difficulty' and 'topic'.")

    # Validate user_sessions collection exists
    if "user_sessions" not in db.list_collection_names():
        db.create_collection("user_sessions")
    print("✅ 'user_sessions' collection ready.")
    print("\n🎉 Phase 1 seeding complete! Check MongoDB Atlas → Browse Collections.")

if __name__ == "__main__":
    seed()
