# DevOnboard Copilot — Self-RAG

A Self-RAG assistant that answers new-engineer questions from private team docs, self-grades its evidence and answers, rewrites weak queries, and falls back to web search only when needed.

## Setup
```bash
uv sync                # creates .venv and installs everything from pyproject.toml
# create .env from .env.example and fill in your keys
uv run jupyter lab
# add a package later: uv add <package>
```
