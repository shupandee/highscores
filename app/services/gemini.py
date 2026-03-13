"""
Gemini-powered study plan generator.
"""

import json
import google.generativeai as genai
from app.config import settings
from app.services.irt import summarise_performance
from app.models.schemas import UserSession


def _configure():
    if not settings.gemini_api_key:
        raise ValueError("GEMINI_API_KEY is not set in environment variables.")
    genai.configure(api_key=settings.gemini_api_key)


async def generate_study_plan(session: UserSession) -> str:
    """
    Call Gemini to produce a personalised 3-step study plan based on the
    student's performance data.
    """
    _configure()

    perf = summarise_performance(session.responses)

    prompt = f"""
You are an expert GRE tutor. A student just completed an adaptive diagnostic test.
Below is their performance data. Create a concise, personalised 3-step study plan
to address their weaknesses.

## Student Performance Data
- Student name: {session.student_name}
- Final ability score: {session.ability_score:.2f} / 1.00
- Questions answered: {session.questions_answered}
- Overall accuracy: {perf.get('overall_accuracy', 0) * 100:.0f}%
- Weak topics (< 50% accuracy): {', '.join(perf.get('weak_topics', [])) or 'None'}

### Topic Breakdown
{json.dumps(perf.get('topic_stats', {}), indent=2)}

## Instructions
- Return exactly 3 numbered steps.
- Each step should be specific, actionable, and reference the student's actual weak areas.
- Keep each step to 2-4 sentences.
- Do NOT add any preamble or sign-off — just the 3 steps.
"""

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()
