from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.connection import connect_db, close_db
from app.routers import session, questions


async def seed_if_empty():
    from app.db.connection import get_database
    db = get_database()
    count = db.questions.count_documents({})
    if count == 0:
        # Inline a few starter questions directly
        questions = [
            {"id": "q-alg-01", "text": "If 3x + 7 = 22, what is the value of x?", "options": ["A) 3", "B) 5", "C) 7", "D) 9"], "correct_answer": "B", "difficulty": 0.1, "topic": "Algebra", "tags": ["linear"]},
            {"id": "q-alg-02", "text": "What is the solution set of |2x - 4| < 6?", "options": ["A) x < 5", "B) -1 < x < 5", "C) x > -1", "D) -5 < x < 1"], "correct_answer": "B", "difficulty": 0.35, "topic": "Algebra", "tags": ["inequalities"]},
            {"id": "q-alg-03", "text": "If f(x) = x² - 3x + 2, for which values of x does f(x) = 0?", "options": ["A) x=1 and x=2", "B) x=-1 and x=-2", "C) x=0 and x=3", "D) x=2 and x=3"], "correct_answer": "A", "difficulty": 0.4, "topic": "Algebra", "tags": ["quadratic"]},
            {"id": "q-voc-01", "text": "Choose the word most similar in meaning to BENEVOLENT:", "options": ["A) Malicious", "B) Charitable", "C) Indifferent", "D) Austere"], "correct_answer": "B", "difficulty": 0.15, "topic": "Vocabulary", "tags": ["synonyms"]},
            {"id": "q-voc-02", "text": "ABSTRUSE most nearly means:", "options": ["A) Entertaining", "B) Repetitive", "C) Difficult to understand", "D) Poorly organized"], "correct_answer": "C", "difficulty": 0.5, "topic": "Vocabulary", "tags": ["synonyms"]},
            {"id": "q-voc-03", "text": "ENERVATE most nearly means:", "options": ["A) To energise", "B) To weaken", "C) To irritate", "D) To enliven"], "correct_answer": "B", "difficulty": 0.7, "topic": "Vocabulary", "tags": ["synonyms"]},
            {"id": "q-geo-01", "text": "A rectangle has length 12 and width 5. What is the diagonal?", "options": ["A) 13", "B) 15", "C) 17", "D) 60"], "correct_answer": "A", "difficulty": 0.2, "topic": "Geometry", "tags": ["Pythagorean"]},
            {"id": "q-geo-02", "text": "A circle has circumference 16π. What is its area?", "options": ["A) 8π", "B) 32π", "C) 64π", "D) 256π"], "correct_answer": "C", "difficulty": 0.4, "topic": "Geometry", "tags": ["circle"]},
            {"id": "q-geo-03", "text": "In triangle ABC, angle A=50° and angle B=70°. What is the exterior angle at C?", "options": ["A) 60°", "B) 120°", "C) 130°", "D) 180°"], "correct_answer": "B", "difficulty": 0.55, "topic": "Geometry", "tags": ["triangles"]},
            {"id": "q-dat-01", "text": "The mean of five numbers is 18. Four are 10,15,20,25. What is the fifth?", "options": ["A) 18", "B) 20", "C) 22", "D) 24"], "correct_answer": "B", "difficulty": 0.2, "topic": "Data Analysis", "tags": ["mean"]},
            {"id": "q-dat-02", "text": "A bag has 4 red, 5 blue, 3 green marbles. Probability of NOT red?", "options": ["A) 1/3", "B) 5/12", "C) 2/3", "D) 3/4"], "correct_answer": "C", "difficulty": 0.35, "topic": "Data Analysis", "tags": ["probability"]},
            {"id": "q-dat-03", "text": "If standard deviation = 0, which must be true?", "options": ["A) All values equal the mean", "B) Mean is 0", "C) Data set is empty", "D) All values are positive"], "correct_answer": "A", "difficulty": 0.55, "topic": "Data Analysis", "tags": ["statistics"]},
            {"id": "q-alg-04", "text": "System: 2x+y=10 and x-y=2. What is y?", "options": ["A) 2", "B) 4", "C) 6", "D) 8"], "correct_answer": "B", "difficulty": 0.3, "topic": "Algebra", "tags": ["systems"]},
            {"id": "q-alg-05", "text": "If log₂(x) = 5, what is x?", "options": ["A) 10", "B) 25", "C) 32", "D) 64"], "correct_answer": "C", "difficulty": 0.6, "topic": "Algebra", "tags": ["logarithms"]},
            {"id": "q-voc-04", "text": "Her ________ approach to negotiations made her an effective diplomat. (never revealing her position)", "options": ["A) Candid", "B) Circumspect", "C) Garrulous", "D) Perfunctory"], "correct_answer": "B", "difficulty": 0.8, "topic": "Vocabulary", "tags": ["sentence completion"]},
            {"id": "q-dat-04", "text": "Dataset: 3,7,7,9,10,12,14. What is the IQR?", "options": ["A) 5", "B) 6", "C) 7", "D) 11"], "correct_answer": "C", "difficulty": 0.7, "topic": "Data Analysis", "tags": ["IQR"]},
            {"id": "q-dat-05", "text": "P(A)=0.4, P(B)=0.5, A and B independent. P(A and B)?", "options": ["A) 0.1", "B) 0.2", "C) 0.45", "D) 0.9"], "correct_answer": "B", "difficulty": 0.5, "topic": "Data Analysis", "tags": ["probability"]},
            {"id": "q-geo-04", "text": "Cylinder radius=3, height=4. Volume? (π≈3.14)", "options": ["A) 37.68", "B) 75.36", "C) 113.04", "D) 150.72"], "correct_answer": "C", "difficulty": 0.45, "topic": "Geometry", "tags": ["volume"]},
            {"id": "q-alg-06", "text": "Sum of three consecutive odd integers is 57. Largest integer?", "options": ["A) 17", "B) 19", "C) 21", "D) 23"], "correct_answer": "C", "difficulty": 0.45, "topic": "Algebra", "tags": ["word problem"]},
            {"id": "q-voc-05", "text": "PERJURY : TESTIMONY is most similar to:", "options": ["A) Plagiarism:Writing", "B) Slander:Reputation", "C) Forgery:Signature", "D) Fraud:Money"], "correct_answer": "A", "difficulty": 0.65, "topic": "Vocabulary", "tags": ["analogies"]},
        ]
        for q in questions:
            db.questions.update_one({"id": q["id"]}, {"$set": q}, upsert=True)
        print(f"✅ Auto-seeded {len(questions)} questions")
    else:
        print(f"✅ {count} questions already in DB")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    await seed_if_empty()
    yield
    await close_db()


app = FastAPI(
    title="Adaptive Diagnostic Engine",
    description="1-Dimension adaptive testing prototype using IRT + Gemini AI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(session.router)
app.include_router(questions.router)


@app.get("/health")
async def health():
    return {"status": "ok"}