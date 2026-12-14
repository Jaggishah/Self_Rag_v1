import logging
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

load_dotenv()

from src.db import init_db, latest_audits, save_audit
from src.ingestion import SUPPORTED, ingest_file, namespace
from src.models import ChatRequest, ChatResponse, UploadResponse
from src.self_rag import run_self_rag

logger = logging.getLogger("cloudops-sentinel")

ROOT = Path(__file__).resolve().parent
UPLOADS = ROOT / "uploads"
UPLOADS.mkdir(exist_ok=True)
MAX_UPLOAD_BYTES = 20 * 1024 * 1024

app = FastAPI(
    title="CloudOps Sentinel — Self-RAG Copilot",
    version="1.0.0",
    description="Self-RAG copilot for cloud operations and incident-response runbooks.",
)
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))


@app.on_event("startup")
def startup():
    init_db()   # create the audit table if missing


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "cloudops-sentinel-self-rag"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest):
    try:
        # run_self_rag is blocking (many LLM calls) -> run it off the event loop
        result = await run_in_threadpool(run_self_rag, payload.question.strip(), payload.thread_id.strip())
        await run_in_threadpool(save_audit, payload.question, result)
        return ChatResponse(**result)
    except Exception:
        logger.exception("chat failed")   # full details stay in the server log
        raise HTTPException(status_code=500, detail="Internal error processing request")


@app.post("/api/upload", response_model=UploadResponse)
async def upload(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED:
        raise HTTPException(status_code=400, detail="Supported: PDF, TXT, MD, DOCX")
    safe_name = Path(file.filename).name   # strips any folder parts (path-traversal safe)
    target = UPLOADS / safe_name
    written = 0
    with target.open("wb") as f:
        while chunk := await file.read(1024 * 1024):
            written += len(chunk)
            if written > MAX_UPLOAD_BYTES:
                f.close()
                target.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail="File too large (max 20 MB)")
            f.write(chunk)
    try:
        count = await run_in_threadpool(ingest_file, target)
        return UploadResponse(filename=safe_name, chunks_indexed=count, namespace=namespace())
    except Exception:
        logger.exception("upload failed")
        raise HTTPException(status_code=500, detail="Internal error ingesting the file")


@app.get("/api/audits")
def audits(limit: int = 20):
    return latest_audits(min(max(limit, 1), 100))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8080, reload=True)
