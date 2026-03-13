"""
ai_insights.py - Generate personalized study plan using DeepSeek V3 via OpenRouter
"""

import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

# OpenRouter is OpenAI-compatible — just change base_url and api_key
client = AsyncOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

MODEL = "openai/gpt-oss-120b:free"


async def generate_study_plan(
    ability_score: float,
    topics_missed: list[str],
    topics_correct: list[str],
    max_difficulty_reached: float,
    total_questions: int,
    correct_count: int,
) -> str:
    """
    Send student performance data to DeepSeek V3 and get a
    personalized 3-step study plan.
    """

    accuracy = round((correct_count / total_questions) * 100, 1)

    prompt = f"""
You are an expert GRE tutor. A student just completed a 10-question adaptive GRE diagnostic test.

Here is their performance summary:
- Final Ability Score: {ability_score:.2f} (scale: -3.0 to 3.0, where 0 is average)
- Overall Accuracy: {accuracy}% ({correct_count}/{total_questions} correct)
- Maximum Difficulty Reached: {max_difficulty_reached:.2f} (scale: 0.1 to 1.0)
- Topics answered CORRECTLY: {', '.join(topics_correct) if topics_correct else 'None'}
- Topics answered INCORRECTLY (weaknesses): {', '.join(topics_missed) if topics_missed else 'None'}

Based on this data, generate a focused and personalized 3-step study plan.

Format your response EXACTLY like this:

STUDY PLAN FOR YOUR GRE PREPARATION
=====================================

Step 1: [Title]
[2-3 sentences with specific, actionable advice targeting their weakest topics]

Step 2: [Title]
[2-3 sentences with practice strategies and resources]

Step 3: [Title]
[2-3 sentences with long-term improvement strategy]

ESTIMATED TIME TO IMPROVEMENT: [X weeks]

Keep it encouraging, specific, and actionable.
"""

    response = await client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are an expert GRE tutor who gives concise, actionable study advice.",
            },
            {"role": "user", "content": prompt},
        ],
        max_tokens=600,
        temperature=0.7,
    )

    return response.choices[0].message.content
