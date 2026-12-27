import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from .rag import Retriever, answer

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
state: dict = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    state["retriever"] = Retriever()
    yield


app = FastAPI(title="FinBase Customer Support Assistant", lifespan=lifespan)


class ChatRequest(BaseModel):
    question: str = Field(max_length=500)
    history: list[str] = Field(default_factory=list, max_length=10, description="Earlier user questions")

    @field_validator("question")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question cannot be empty")
        return value.strip()


@app.get("/api/health")
def health():
    r = state["retriever"]
    return {"chunks": len(r.chunks), "retrieval": r.mode, "llm": bool(os.getenv("GEMINI_API_KEY"))}


@app.post("/api/chat")
def chat(body: ChatRequest):
    try:
        return answer(state["retriever"], body.question, body.history)
    except Exception:
        logging.exception("chat failed")
        raise HTTPException(502, "The answer service is unavailable. Please try again.")


DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if DIST.exists():
    app.mount("/", StaticFiles(directory=DIST, html=True))
