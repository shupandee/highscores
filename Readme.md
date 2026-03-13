# 🧠 Adaptive Diagnostic Engine

A 1-Dimension Adaptive Testing system for GRE-style assessments, powered by **Item Response Theory (IRT)** and **Google Gemini AI** for personalised study plans.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- MongoDB (local or Atlas)
- A Google Gemini API key ([get one free](https://aistudio.google.com/app/apikey))

### 1. Clone & install

```bash
git clone <your-repo-url>
cd adaptive-engine
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your values:
```

```
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=adaptive_engine
GEMINI_API_KEY=your_key_here
```

### 3. Seed the database

```bash
python scripts/seed_questions.py
```

### 4. Run the server

```bash
uvicorn app.main:app --reload
```

API is live at `http://localhost:8000`
Interactive docs at `http://localhost:8000/docs`

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/session/start` | Create a new test session |
| `GET` | `/session/{session_id}` | Get session status & study plan |
| `GET` | `/next-question/{session_id}` | Fetch the next adaptive question |
| `POST` | `/submit-answer` | Submit an answer and update ability |
| `GET` | `/health` | Health check |

### Example Flow

```bash
# 1. Start a session
curl -X POST http://localhost:8000/session/start \
  -H "Content-Type: application/json" \
  -d '{"student_name": "Alice", "max_questions": 10}'
# → {"session_id": "abc-123", ...}

# 2. Get next question
curl http://localhost:8000/next-question/abc-123
# → {"id": "q-alg-02", "text": "...", "options": [...], ...}

# 3. Submit answer
curl -X POST http://localhost:8000/submit-answer \
  -H "Content-Type: application/json" \
  -d '{"session_id": "abc-123", "question_id": "q-alg-02", "answer": "B"}'
# → {"ability_score": 0.62, "questions_answered": 1, ...}

# 4. Repeat steps 2–3 until is_complete = true

# 5. Get study plan
curl http://localhost:8000/session/abc-123
# → {"study_plan": "Step 1: ...\nStep 2: ...\nStep 3: ..."}
```

---

## 🔢 Adaptive Algorithm — How It Works

### Model: 1-Parameter IRT (Rasch Model)

The probability a student with ability **θ** answers a question with difficulty **b** correctly is:

```
P(correct | θ, b) = 1 / (1 + e^(-(θ - b)))
```

All scores live in `[0, 1]` for the API, but are internally mapped to `[-3, 3]` for IRT math (a standard range representing ±3 standard deviations).

### Ability Update (Newton-Raphson Step)

After every answer:

```
θ_new = θ + (observed - expected) / Fisher_Information(θ, b)
```

Where:
- `observed` = 1 if correct, 0 if incorrect
- `expected` = P(correct | θ, b)  (the Rasch probability)
- `Fisher_Information` = P × (1 - P)  (controls step size)

This converges quickly: the step is large when the model is uncertain and small when it's confident.

### Question Selection

The next question targets a difficulty close to the student's current `θ` — this is where Fisher Information is maximised (most informative question possible). A ±0.1 heuristic nudge (harder if correct, easier if incorrect) provides early exploration before convergence.

### Why IRT over a Simple ±0.1 Heuristic?

A naive system just adds/subtracts a fixed step. IRT is mathematically grounded:
- Accounts for how surprising a result is (barely-missed vs. completely wrong)
- Converges to a stable estimate as evidence accumulates
- Is the industry standard in psychometrics (GRE, GMAT use IRT)

---

## 🤖 AI Log — How Gemini Was Used

### What Gemini does
After a session ends, the student's full performance data (topic-by-topic accuracy, average difficulty reached, weak topics) is sent to **Gemini 1.5 Flash** with a structured prompt requesting a **3-step personalised study plan** targeting their specific weaknesses.

### Prompt design
The prompt includes:
- Numerical performance data in structured form
- Explicit output format constraints (exactly 3 steps, no preamble)
- Role framing ("you are an expert GRE tutor")

This reliably produces concise, actionable plans grounded in the actual test data.

### Where AI accelerated development
- **Schema design**: Used AI to iterate on the Pydantic model design rapidly
- **IRT formula verification**: Cross-checked Newton-Raphson update math
- **Question writing**: All 25 GRE-style questions were drafted with AI assistance and then reviewed

### Where AI fell short
- **Motor async patterns**: The async MongoDB driver (Motor) has subtle differences from the sync PyMongo driver — AI suggestions sometimes mixed them up and required manual correction
- **IRT scale mapping**: The `[0,1] ↔ [-3,3]` conversion needed careful manual design — AI suggested naive linear scaling that broke edge cases at the boundaries

---

## 🗂️ Project Structure

```
adaptive-engine/
├── app/
│   ├── main.py              # FastAPI app, lifespan handlers
│   ├── config.py            # Pydantic settings (env vars)
│   ├── db/
│   │   └── connection.py    # Motor async MongoDB client
│   ├── models/
│   │   └── schemas.py       # All Pydantic models
│   ├── routers/
│   │   ├── session.py       # POST /session/start, GET /session/{id}
│   │   └── questions.py     # GET /next-question, POST /submit-answer
│   └── services/
│       ├── irt.py           # IRT math: ability update, next difficulty
│       ├── gemini.py        # Gemini study plan generation
│       ├── question_service.py  # DB queries for questions
│       └── session_service.py   # DB CRUD for sessions
├── scripts/
│   └── seed_questions.py    # Seeds 25 GRE-style questions
├── requirements.txt
├── .env.example
└── README.md
```

---

## 📊 MongoDB Schema

### `questions` collection

```json
{
  "id": "q-alg-02",
  "text": "What is the solution set of |2x - 4| < 6?",
  "options": ["A) x < 5", "B) -1 < x < 5", "C) x > -1", "D) -5 < x < 1"],
  "correct_answer": "B",
  "difficulty": 0.35,
  "topic": "Algebra",
  "tags": ["absolute value", "inequalities"]
}
```

Indexed on: `id` (unique), `difficulty`, `topic`

### `sessions` collection

```json
{
  "session_id": "uuid",
  "student_name": "Alice",
  "ability_score": 0.62,
  "current_difficulty": 0.55,
  "questions_answered": 5,
  "max_questions": 10,
  "responses": [
    {
      "question_id": "q-alg-02",
      "topic": "Algebra",
      "difficulty": 0.35,
      "is_correct": true,
      "answered_at": "2024-01-01T10:00:00"
    }
  ],
  "is_complete": false,
  "study_plan": null,
  "created_at": "2024-01-01T09:55:00"
}
```
