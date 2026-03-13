import asyncio

async def seed():
    import mongomock
    from app.config import settings  # add this
    from scripts.seed_questions import QUESTIONS  # remove this line, QUESTIONS is already in the file

    mongo_client = mongomock.MongoClient()
    db = mongo_client[settings.database_name]

    db.questions.create_index("id", unique=True)
    db.questions.create_index("difficulty")
    db.questions.create_index("topic")
    db.sessions.create_index("session_id", unique=True)

    for q in QUESTIONS:
        db.questions.update_one(
            {"id": q["id"]},
            {"$set": q},
            upsert=True,
        )

    count = db.questions.count_documents({})
    print(f"✅ Seeded {len(QUESTIONS)} questions. Total in DB: {count}")
    mongo_client.close()


if __name__ == "__main__":
    asyncio.run(seed())