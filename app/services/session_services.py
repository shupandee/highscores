from typing import Optional
from app.db.connection import get_database
from app.models.schemas import UserSession


async def create_session(session: UserSession) -> UserSession:
    db = get_database()
    await db.sessions.insert_one(session.model_dump())
    return session


async def get_session(session_id: str) -> Optional[UserSession]:
    db = get_database()
    doc = await db.sessions.find_one({"session_id": session_id})
    if doc:
        doc.pop("_id", None)
        return UserSession(**doc)
    return None


async def update_session(session: UserSession) -> None:
    db = get_database()
    await db.sessions.replace_one(
        {"session_id": session.session_id},
        session.model_dump(),
    )
