"""
Seed MongoDB with 25 GRE-style questions covering Algebra, Vocabulary,
Geometry, Data Analysis, and Reading Comprehension.

Usage:
    python scripts/seed_questions.py
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

QUESTIONS = [
    # ── Algebra ──────────────────────────────────────────────────────────────
    {
        "id": "q-alg-01",
        "text": "If 3x + 7 = 22, what is the value of x?",
        "options": ["A) 3", "B) 5", "C) 7", "D) 9"],
        "correct_answer": "B",
        "difficulty": 0.1,
        "topic": "Algebra",
        "tags": ["linear equations", "basic"],
    },
    {
        "id": "q-alg-02",
        "text": "What is the solution set of |2x - 4| < 6?",
        "options": ["A) x < 5", "B) -1 < x < 5", "C) x > -1", "D) -5 < x < 1"],
        "correct_answer": "B",
        "difficulty": 0.35,
        "topic": "Algebra",
        "tags": ["absolute value", "inequalities"],
    },
    {
        "id": "q-alg-03",
        "text": "If f(x) = x² - 3x + 2, for which values of x does f(x) = 0?",
        "options": ["A) x = 1 and x = 2", "B) x = -1 and x = -2", "C) x = 0 and x = 3", "D) x = 2 and x = 3"],
        "correct_answer": "A",
        "difficulty": 0.4,
        "topic": "Algebra",
        "tags": ["quadratic", "factoring"],
    },
    {
        "id": "q-alg-04",
        "text": "A system of equations: 2x + y = 10 and x - y = 2. What is y?",
        "options": ["A) 2", "B) 4", "C) 6", "D) 8"],
        "correct_answer": "B",
        "difficulty": 0.3,
        "topic": "Algebra",
        "tags": ["systems", "linear"],
    },
    {
        "id": "q-alg-05",
        "text": "If x² - 9 = 0 and x > 0, which of the following must be true?\n\nColumn A: x\nColumn B: √9",
        "options": ["A) Column A is greater", "B) Column B is greater", "C) Both are equal", "D) Cannot be determined"],
        "correct_answer": "C",
        "difficulty": 0.5,
        "topic": "Algebra",
        "tags": ["quantitative comparison", "roots"],
    },
    {
        "id": "q-alg-06",
        "text": "If log₂(x) = 5, what is x?",
        "options": ["A) 10", "B) 25", "C) 32", "D) 64"],
        "correct_answer": "C",
        "difficulty": 0.6,
        "topic": "Algebra",
        "tags": ["logarithms"],
    },
    {
        "id": "q-alg-07",
        "text": "The sum of three consecutive odd integers is 57. What is the largest integer?",
        "options": ["A) 17", "B) 19", "C) 21", "D) 23"],
        "correct_answer": "C",
        "difficulty": 0.45,
        "topic": "Algebra",
        "tags": ["word problem", "consecutive integers"],
    },
    # ── Vocabulary ────────────────────────────────────────────────────────────
    {
        "id": "q-voc-01",
        "text": "Choose the word most similar in meaning to BENEVOLENT:",
        "options": ["A) Malicious", "B) Charitable", "C) Indifferent", "D) Austere"],
        "correct_answer": "B",
        "difficulty": 0.15,
        "topic": "Vocabulary",
        "tags": ["synonyms", "adjectives"],
    },
    {
        "id": "q-voc-02",
        "text": "The professor's lecture was so ABSTRUSE that most students left more confused than when they arrived.\n\nAbstruse most nearly means:",
        "options": ["A) Entertaining", "B) Repetitive", "C) Difficult to understand", "D) Poorly organized"],
        "correct_answer": "C",
        "difficulty": 0.5,
        "topic": "Vocabulary",
        "tags": ["context", "adjectives"],
    },
    {
        "id": "q-voc-03",
        "text": "Select the pair that best expresses a relationship similar to: PERJURY : TESTIMONY",
        "options": [
            "A) Plagiarism : Writing",
            "B) Slander : Reputation",
            "C) Forgery : Signature",
            "D) Fraud : Money",
        ],
        "correct_answer": "A",
        "difficulty": 0.65,
        "topic": "Vocabulary",
        "tags": ["analogies", "relationships"],
    },
    {
        "id": "q-voc-04",
        "text": "ENERVATE most nearly means:",
        "options": ["A) To energise", "B) To weaken", "C) To irritate", "D) To enliven"],
        "correct_answer": "B",
        "difficulty": 0.7,
        "topic": "Vocabulary",
        "tags": ["synonyms", "verbs"],
    },
    {
        "id": "q-voc-05",
        "text": "Choose the answer that best completes the sentence:\nHer ________ approach to negotiations—never revealing her true position—made her an effective diplomat.",
        "options": ["A) Candid", "B) Circumspect", "C) Garrulous", "D) Perfunctory"],
        "correct_answer": "B",
        "difficulty": 0.8,
        "topic": "Vocabulary",
        "tags": ["sentence completion", "context"],
    },
    # ── Geometry ─────────────────────────────────────────────────────────────
    {
        "id": "q-geo-01",
        "text": "A rectangle has a length of 12 and a width of 5. What is the length of its diagonal?",
        "options": ["A) 13", "B) 15", "C) 17", "D) 60"],
        "correct_answer": "A",
        "difficulty": 0.2,
        "topic": "Geometry",
        "tags": ["Pythagorean theorem", "rectangle"],
    },
    {
        "id": "q-geo-02",
        "text": "A circle has a circumference of 16π. What is its area?",
        "options": ["A) 8π", "B) 32π", "C) 64π", "D) 256π"],
        "correct_answer": "C",
        "difficulty": 0.4,
        "topic": "Geometry",
        "tags": ["circle", "area", "circumference"],
    },
    {
        "id": "q-geo-03",
        "text": "In triangle ABC, angle A = 50° and angle B = 70°. What is the measure of the exterior angle at C?",
        "options": ["A) 60°", "B) 120°", "C) 130°", "D) 180°"],
        "correct_answer": "B",
        "difficulty": 0.55,
        "topic": "Geometry",
        "tags": ["triangles", "exterior angle"],
    },
    {
        "id": "q-geo-04",
        "text": "A cylinder has a radius of 3 and height of 4. What is its volume? (use π ≈ 3.14)",
        "options": ["A) 37.68", "B) 75.36", "C) 113.04", "D) 150.72"],
        "correct_answer": "C",
        "difficulty": 0.45,
        "topic": "Geometry",
        "tags": ["cylinder", "volume"],
    },
    {
        "id": "q-geo-05",
        "text": "Two parallel lines are cut by a transversal. If one co-interior (same-side interior) angle is 110°, what is the other?",
        "options": ["A) 70°", "B) 80°", "C) 110°", "D) 120°"],
        "correct_answer": "A",
        "difficulty": 0.3,
        "topic": "Geometry",
        "tags": ["parallel lines", "transversal", "angles"],
    },
    # ── Data Analysis ─────────────────────────────────────────────────────────
    {
        "id": "q-dat-01",
        "text": "The mean of five numbers is 18. If four of the numbers are 10, 15, 20, and 25, what is the fifth?",
        "options": ["A) 18", "B) 20", "C) 22", "D) 24"],
        "correct_answer": "B",
        "difficulty": 0.2,
        "topic": "Data Analysis",
        "tags": ["mean", "arithmetic"],
    },
    {
        "id": "q-dat-02",
        "text": "A bag contains 4 red, 5 blue, and 3 green marbles. If one marble is drawn at random, what is the probability it is NOT red?",
        "options": ["A) 1/3", "B) 5/12", "C) 2/3", "D) 3/4"],
        "correct_answer": "C",
        "difficulty": 0.35,
        "topic": "Data Analysis",
        "tags": ["probability", "complementary events"],
    },
    {
        "id": "q-dat-03",
        "text": "The standard deviation of a data set is 0. Which statement must be true?",
        "options": [
            "A) All values equal the mean",
            "B) The mean is 0",
            "C) The data set is empty",
            "D) All values are positive",
        ],
        "correct_answer": "A",
        "difficulty": 0.55,
        "topic": "Data Analysis",
        "tags": ["standard deviation", "statistics"],
    },
    {
        "id": "q-dat-04",
        "text": "A dataset: 3, 7, 7, 9, 10, 12, 14. What is the interquartile range (IQR)?",
        "options": ["A) 5", "B) 6", "C) 7", "D) 11"],
        "correct_answer": "C",
        "difficulty": 0.7,
        "topic": "Data Analysis",
        "tags": ["IQR", "quartiles", "statistics"],
    },
    {
        "id": "q-dat-05",
        "text": "Two events A and B are independent. P(A) = 0.4 and P(B) = 0.5. What is P(A and B)?",
        "options": ["A) 0.1", "B) 0.2", "C) 0.45", "D) 0.9"],
        "correct_answer": "B",
        "difficulty": 0.5,
        "topic": "Data Analysis",
        "tags": ["probability", "independence"],
    },
    # ── Reading Comprehension ─────────────────────────────────────────────────
    {
        "id": "q-rc-01",
        "text": (
            "Passage: 'The printing press, invented by Gutenberg around 1440, democratized knowledge "
            "by making books affordable. Within 50 years, over 20 million books were printed in Europe.'\n\n"
            "The passage primarily suggests that the printing press:"
        ),
        "options": [
            "A) Was Gutenberg's most famous invention",
            "B) Made information more widely accessible",
            "C) Was the first printing technology in Europe",
            "D) Caused a decline in handwritten manuscripts",
        ],
        "correct_answer": "B",
        "difficulty": 0.25,
        "topic": "Reading Comprehension",
        "tags": ["main idea", "passage analysis"],
    },
    {
        "id": "q-rc-02",
        "text": (
            "Passage: 'Critics argue that social media fosters echo chambers—environments where users "
            "only encounter views that confirm their own. Proponents counter that it exposes users to "
            "a broader range of perspectives than traditional media ever could.'\n\n"
            "The author's purpose in presenting both views is to:"
        ),
        "options": [
            "A) Argue that echo chambers are harmful",
            "B) Present a balanced overview of the debate",
            "C) Suggest that traditional media is superior",
            "D) Conclude that social media should be regulated",
        ],
        "correct_answer": "B",
        "difficulty": 0.6,
        "topic": "Reading Comprehension",
        "tags": ["author's purpose", "critical reasoning"],
    },
    {
        "id": "q-rc-03",
        "text": (
            "Passage: 'While correlation can suggest a relationship between two variables, it does not "
            "establish causation. Many studies confuse this distinction, leading to erroneous conclusions "
            "that one variable causes changes in another.'\n\n"
            "Which of the following, if true, would most strengthen the passage's argument?"
        ),
        "options": [
            "A) Controlled experiments are the gold standard for establishing causation.",
            "B) Correlation coefficients close to 1 indicate a strong relationship.",
            "C) Most published studies correctly distinguish correlation from causation.",
            "D) Variables with no theoretical link are rarely studied together.",
        ],
        "correct_answer": "A",
        "difficulty": 0.85,
        "topic": "Reading Comprehension",
        "tags": ["strengthen argument", "critical reasoning", "research methods"],
    },
]


async def seed():
    client = AsyncIOMotorClient(settings.mongodb_uri)
    db = client[settings.database_name]

    # Create indexes
    await db.questions.create_index("id", unique=True)
    await db.questions.create_index("difficulty")
    await db.questions.create_index("topic")
    await db.sessions.create_index("session_id", unique=True)

    # Upsert questions
    for q in QUESTIONS:
        await db.questions.update_one(
            {"id": q["id"]},
            {"$set": q},
            upsert=True,
        )

    count = await db.questions.count_documents({})
    print(f"✅ Seeded {len(QUESTIONS)} questions. Total in DB: {count}")
    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
