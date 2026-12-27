**Live app:** https://finbase-customer-support-assistant-15th.onrender.com (free hosting: the first load can take about a minute)
# FinBase Customer Support Assistant

RAG assistant over six FinBase policy PDFs, with citations and refusal when unsupported.

## Architecture
PDFs -> PyMuPDF -> clean + section-aware chunks + dedup -> MiniLM (fastembed) -> ChromaDB
Question -> (follow-up rewrite) -> BM25 + vector search, rank fusion -> Gemini -> answer + citations
React UI -> FastAPI
```mermaid
flowchart LR
  P[6 PDFs] --> C[Clean, chunk, dedup] --> E[MiniLM embeddings] --> V[(ChromaDB)]
  C --> B[BM25 index]
  U[React UI] --> A[FastAPI] --> R[Hybrid retrieval]
  V --> R
  B --> R
  R --> G[Gemini] --> O[Answer + citations] --> U
```

## Choices
- Chunking: split on section and FAQ headings, max about 900 characters; near-identical FAQ copies removed, differing amounts kept.
- Rupee symbols that extract as a black square are repaired.
- Citations are built from stored metadata, not model text. Uncited answers are refused.
- fastembed instead of Sentence Transformers: same MiniLM model without PyTorch.

## Run
Backend (Python 3.12), from `backend/`: create a venv, `pip install -r requirements.txt`,
copy `.env.example` to `.env`, then `uvicorn app.main:app --reload`.
Frontend (Node 22), from `frontend/`: `npm ci && npm run dev`, open http://localhost:5173.
Single server: `npm run build`, restart the backend, open http://127.0.0.1:8000.

## Environment variables
| Name | Purpose |
|---|---|
| GEMINI_API_KEY | Without it the app shows the closest passage instead of a written answer |
| GEMINI_MODEL | Model name, default `gemini-flash-latest` |
| RETRIEVAL_MODE | `hybrid` (default) or `bm25` |
| MAX_DISTANCE | Cosine distance cut-off for refusal (needs tuning) |

## API (interactive docs at /docs)
- `GET /api/health`
- `POST /api/chat` `{"question": "...", "history": ["earlier question"]}` returns `answer, sources, grounded, mode`

## Evaluation (20 questions: 16 answerable, 4 unanswerable)
From `backend/`: `python -m eval.evaluate` (retrieval), add `--llm` for answers, citations and refusals.
Measured (hybrid search, Gemini): retrieval hit 1.00, MRR 0.92, source precision 0.99;
keyword correctness 17/17, correct source cited 17/17, refusals 3/3.
Retrieval can return up to 8 passages. Fixes were made after seeing these questions, so
these scores are optimistic. Keyword checks do not replace manual review.
## Limitations
Keyword scoring is a rough correctness check, so review answers by hand. Without an API key,
refusal of off-topic questions is weak.
