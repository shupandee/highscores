from fastapi import APIRouter, HTTPException
from app.models.schemas import StartSessionRequest, UserSession, SessionSummary
from app.services.session_service import create_session, get_session

router = APIRouter(prefix="/session", tags=["Session"])


@router.post("/start", response_model=SessionSummary, status_code=201)
async def start_session(body: StartSessionRequest):
    """Create a new test session for a student."""
    session = UserSession(
        student_name=body.student_name,
        max_questions=body.max_questions,
    )
    await create_session(session)
    return SessionSummary(
        session_id=session.session_id,
        student_name=session.student_name,
        ability_score=session.ability_score,
        questions_answered=session.questions_answered,
        is_complete=session.is_complete,
    )


@router.get("/{session_id}", response_model=SessionSummary)
async def get_session_status(session_id: str):
    """Get current status (and study plan if complete) for a session."""
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionSummary(
        session_id=session.session_id,
        student_name=session.student_name,
        ability_score=round(session.ability_score, 3),
        questions_answered=session.questions_answered,
        is_complete=session.is_complete,
        study_plan=session.study_plan,
    )
