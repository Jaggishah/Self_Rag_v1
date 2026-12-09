# DevOnboard Copilot — Self-RAG

A Self-RAG assistant that answers new-engineer questions from private team docs, self-grades its evidence and answers, rewrites weak queries, and falls back to web search only when needed.

## Setup
```bash
uv sync                # creates .venv and installs everything from pyproject.toml
# create .env from .env.example and fill in your keys
uv run jupyter lab
# add a package later: uv add <package>
```

## 3-Day Timeline (FastAPI version — we write the code ourselves)

Target structure
```
app.py                 # FastAPI endpoints
data_ingestion.py      # build the Pinecone KB
src/config.py  src/ingestion.py  src/vectorstore.py  src/models.py  src/self_rag.py
static/index.html      # simple chat UI
documents/  uploads/  data/
```
Use the Day 1–3 notebooks to prototype each piece first, then move it into `src/`.

### Day 1 — Knowledge base
- [ ] `.env` with OpenAI / Pinecone / Tavily keys
- [ ] `src/config.py` — load all settings in one place
- [ ] Pick domain + add 3–5 docs to `documents/`
- [ ] `src/ingestion.py` — load PDF/MD/TXT/DOCX, chunk (800/160), stable chunk IDs
- [ ] `src/vectorstore.py` — embeddings, create/validate Pinecone index, retriever
- [ ] `data_ingestion.py` — one-command KB build
- [ ] Test: 5 questions return sensible chunks (`day1` notebook)

### Day 2 — Self-RAG graph
- [ ] State + structured outputs (decision, relevance, support, usefulness, rewrite)
- [ ] Nodes: decide retrieval, retrieve, grade, rewrite, generate
- [ ] Self-checks: IsSUP (grounded?) -> revise loop, IsUSE (useful?)
- [ ] Routers + retry limits, `no_answer` fallback
- [ ] Test every node alone, then the whole graph (`day2` notebook)
- [ ] Move into `src/self_rag.py` with `run_self_rag(question, thread_id)`

### Day 3 — Fallback, memory, API, demo
- [ ] Tavily web search fallback (internal fails -> rewrite -> web -> grade)
- [ ] SQLite checkpointer + `thread_id` + `contextualize` node for follow-ups
- [ ] `src/models.py` — request/response models
- [ ] `app.py` — `POST /api/chat`, `POST /api/upload`, `GET /api/health`
- [ ] `static/index.html` — chat box, route/trace display, upload
- [ ] 4 demo scenarios: private docs, follow-up memory, web fallback, nothing found
- [ ] README polish + short demo recording
