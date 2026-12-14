# CloudOps Sentinel — Self-RAG Incident Response Copilot

A Self-RAG assistant for on-call engineers. It answers operations questions from private runbooks and SOPs, **checks its own work**, rewrites weak queries, falls back to web search only when needed, and says "I don't know" instead of guessing.

![CloudOps Sentinel main page](docs/screenshot_main.png)

## What makes it Self-RAG

A plain RAG app retrieves and answers. This one adds self-checks at each step and loops back to repair problems:

| Check | Node | Question |
|---|---|---|
| Retrieve? | `decide_retrieval` | Does this question need documents at all? |
| IsREL | `grade_relevance` | Is each retrieved chunk relevant? |
| IsSUP | `check_support` → `revise_answer` | Is every claim in the answer backed by the evidence? |
| IsUSE | `check_usefulness` | Does the answer actually address the question? |

If a check fails, the graph rewrites the query, revises the answer, or escalates from private docs to web search. Retry limits stop the loops, and a `no_answer` fallback covers the case where nothing reliable is found.

## Architecture

![Architecture diagram](docs/architecture_diagram.png)

> The diagram is the reference design this project was modelled on. **This build differs in two ways:** it uses Groq (LLM) and Gemini (embeddings) by default, with OpenAI available as an option, and it has no Docker/DigitalOcean deployment yet.

```
Browser ── POST /api/chat ──► FastAPI (app.py) ──► run_self_rag() ──► LangGraph (src/self_rag.py)
                                   │                                     ├─ Pinecone  (private docs)
                                   │                                     ├─ Tavily    (web fallback)
                                   ▼                                     └─ Groq / OpenAI (LLM)
                       SQLite audit log (src/db.py)        SQLite checkpointer (conversation memory)
```

## Project structure

```
app.py               FastAPI server: /api/chat, /api/upload, /api/health, /api/audits
data_ingestion.py    One command to build the Pinecone knowledge base
src/config.py        All settings, read from environment variables
src/ingestion.py     Load PDF/TXT/MD/DOCX → chunk (800/160) → stable chunk IDs → Pinecone
src/vectorstore.py   Embeddings (Gemini or OpenAI), Pinecone index, retriever
src/self_rag.py      The LangGraph Self-RAG graph and run_self_rag()
src/models.py        Request/response models
src/db.py            SQLite audit log
templates/           index.html (chat page)
static/              app.js, styles.css
documents/           Source documents to index
```

## Setup

```bash
uv sync                      # create .venv and install dependencies
cp .env.example .env         # then fill in your keys
python data_ingestion.py     # build the knowledge base from ./documents
python app.py                # start the server on http://localhost:8080
```

### Choosing providers (`.env`)

| Variable | Options | Default |
|---|---|---|
| `LLM_PROVIDER` | `groq`, `openai` | `groq` |
| `EMBEDDING_PROVIDER` | `gemini`, `openai` | `gemini` |

Keys needed: `PINECONE_API_KEY`, `TAVILY_API_KEY`, plus the key for each provider you choose (`GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`).

> **Use a different `PINECONE_INDEX_NAME` for each embedding provider.** Vectors from different models are not compatible, and mixing them gives poor retrieval with no error.

Other tunables: `TOP_K`, `MAX_SUPPORT_RETRIES`, `MAX_RETRIEVAL_REWRITES`, `MAX_WEB_REWRITES`.

## API

| Endpoint | Purpose |
|---|---|
| `POST /api/chat` | `{question, thread_id}` → answer, route, sources, trace, memory turns |
| `POST /api/upload` | Upload a PDF/TXT/MD/DOCX and index it |
| `GET /api/health` | Health check |
| `GET /api/audits` | Latest audit-log entries |

Re-use the same `thread_id` to continue a conversation; follow-up questions are rewritten into standalone questions using the saved memory.

## Notes

- Errors are logged on the server; the API returns generic messages to clients.
- `/api/audits` has no authentication. Add auth before exposing the app beyond localhost.
- Web answers come from search results and are not verified.
