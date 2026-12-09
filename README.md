# DevOnboard Copilot — Self-RAG, built in 3 days

A Self-RAG assistant that answers new-engineer questions from private team docs, self-grades its evidence and answers, rewrites weak queries, and falls back to web search only when needed. Built from scratch in notebooks, modelled on the reference project `CloudOps-Sentinel-Copilot-main` (not tracked by git).

| Day | Notebook | You finish with |
|---|---|---|
| 1 | `day1_ingestion_and_retrieval.ipynb` | Docs chunked, embedded, in Pinecone; retrieval tested |
| 2 | `day2_self_rag_graph.ipynb` | LangGraph: decide → retrieve → grade → rewrite → generate → IsSUP → IsUSE |
| 3 | `day3_web_fallback_memory_demo.ipynb` | Tavily fallback, SQLite memory, eval table, demo |

## Setup
```bash
uv sync                # creates .venv and installs everything from pyproject.toml
cp .env.example .env   # fill in keys
uv run jupyter lab     # or open the notebooks in VS Code and pick the .venv kernel
# add a package later: uv add <package>
```

## Make it yours
Swap `documents/` for your own domain and rewrite the prompts in Day 2 — the architecture stays the same.
