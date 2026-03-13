from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.connection import connect_db, close_db
from app.routers import session, questions


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


app = FastAPI(
    title="Adaptive Diagnostic Engine",
    description="1-Dimension adaptive testing prototype using IRT + Gemini AI",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(session.router)
app.include_router(questions.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
