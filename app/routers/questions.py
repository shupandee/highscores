from fastapi import APIRouter, HTTPException
from app.models.schemas import QuestionOut, SubmitAnswerRequest, SessionSummary, ResponseRecord
from app.services.session_service import get_session, update_session
from app.services.question_service import find_question, get_question_by_id, to_question_out
from app.services.irt import update_ability, next_difficulty
from app.services.gemini import generate_study_plan

router = APIRouter(tags=["Questions"])


@router.get("/next-question/{session_id}", response_model=QuestionOut)
async def get_next_question(session_id: str):
    """
    Return the next adaptive question for the session.
    Difficulty is chosen based on the student's current estimated ability.
    """
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.is_complete:
        raise HTTPException(status_code=400, detail="Session is already complete")

    used_ids = [r.question_id for r in session.responses]
    question = await find_question(
        target_difficulty=session.current_difficulty,
        used_ids=used_ids,
    )
    if not question:
        raise HTTPException(status_code=404, detail="No more questions available")

    return to_question_out(question)


@router.post("/submit-answer", response_model=SessionSummary)
async def submit_answer(body: SubmitAnswerRequest):
    """
    Record the student's answer and update their ability score (IRT).
    If the session is now complete, triggers the Gemini study-plan generation.
    """
    session = await get_session(body.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.is_complete:
        raise HTTPException(status_code=400, detail="Session is already complete")

    question = await get_question_by_id(body.question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    # Evaluate answer (case-insensitive, strip whitespace)
    is_correct = body.answer.strip().upper() == question.correct_answer.strip().upper()

    # IRT ability update
    new_ability = update_ability(
        current_ability=session.ability_score,
        question_difficulty=question.difficulty,
        is_correct=is_correct,
    )

    # Next target difficulty
    new_difficulty = next_difficulty(
        current_ability=new_ability,
        is_correct=is_correct,
    )

    # Record response
    session.responses.append(
        ResponseRecord(
            question_id=question.id,
            topic=question.topic,
            difficulty=question.difficulty,
            is_correct=is_correct,
        )
    )

    session.ability_score = new_ability
    session.current_difficulty = new_difficulty
    session.questions_answered += 1

    # Check completion
    if session.questions_answered >= session.max_questions:
        session.is_complete = True
        try:
            session.study_plan = await generate_study_plan(session)
        except Exception as e:
            session.study_plan = f"[Study plan generation failed: {e}]"

    await update_session(session)

    return SessionSummary(
        session_id=session.session_id,
        student_name=session.student_name,
        ability_score=round(session.ability_score, 3),
        questions_answered=session.questions_answered,
        is_complete=session.is_complete,
        study_plan=session.study_plan,
    )
