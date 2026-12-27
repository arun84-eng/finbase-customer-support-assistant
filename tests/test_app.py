import os

os.environ["RETRIEVAL_MODE"] = "bm25"  # tests run without model download or API key

from fastapi.testclient import TestClient

from app.ingest import load_chunks
from app.main import app


def test_ingest_covers_all_documents_and_repairs_rupee():
    chunks = load_chunks()
    assert len({c["source"] for c in chunks}) == 6
    assert not any("■" in c["text"] for c in chunks)


def test_chat_cites_and_validates(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with TestClient(app) as client:
        ok = client.post("/api/chat", json={"question": "loan foreclosure charge before 24 months"}).json()
        assert ok["sources"][0]["source"] == "sample_5.pdf"
        assert client.post("/api/chat", json={"question": "   "}).status_code == 422
