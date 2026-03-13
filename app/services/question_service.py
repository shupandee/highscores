from typing import Optional
from app.db.connection import get_database
from app.models.schemas import Question, QuestionOut


async def get_question_by_id(question_id: str) -> Optional[Question]:
    db = get_database()
    doc = db.questions.find_one({"id": question_id})
    if doc:
        doc.pop("_id", None)
        return Question(**doc)
    return None


async def find_question(
    target_difficulty: float,
    used_ids: list,
    tolerance: float = 0.15,
) -> Optional[Question]:
    db = get_database()

    for tol in [tolerance, 0.25, 0.40, 1.0]:
        docs = list(db.questions.find(
            {
                "id": {"$nin": used_ids},
                "difficulty": {
                    "$gte": max(0.1, target_difficulty - tol),
                    "$lte": min(1.0, target_difficulty + tol),
                },
            }
        ))
        if docs:
            docs.sort(key=lambda d: abs(d["difficulty"] - target_difficulty))
            doc = docs[0]
            doc.pop("_id", None)
            return Question(**doc)

    return None


def to_question_out(q: Question) -> QuestionOut:
    return QuestionOut(
        id=q.id,
        text=q.text,
        options=q.options,
        difficulty=q.difficulty,
        topic=q.topic,
        tags=q.tags,
    )