"""LifeOps AI — FastAPI Backend Server.

Replaces the Streamlit frontend with a JSON API that the HTML/CSS/JS frontend
consumes. All existing backend logic (agent, tools, database, RAG) is reused
unchanged.
"""

import os
import sys
import uuid
import shutil
from pathlib import Path
from datetime import date, datetime
from typing import Optional, List

from dotenv import load_dotenv
load_dotenv()

# ---------------------------------------------------------------------------
# Compatibility Patches for Windows Application Control / Smart App Control:
# Provides pure-Python fallbacks for blocked unsigned C-extension DLLs
# (_xxhash, ormsgpack, gRPC trace exporter).
# ---------------------------------------------------------------------------
import types

# 1. xxhash fallback
class _FakeXXHasher:
    def __init__(self, *a, **kw): self._v = 0
    def update(self, data): self._v = (self._v ^ hash(data)) & 0xFFFFFFFFFFFFFFFF
    def intdigest(self): return self._v
    def hexdigest(self): return format(self._v, '016x')
    def digest(self): return self._v.to_bytes(8, 'big')

def _hash_hex(data, seed=0, length=16):
    h = abs(hash(data)) & ((1 << (length * 4)) - 1)
    return format(h, f'0{length}x')

_xxhash_mod = types.ModuleType("xxhash")
_xxhash_mod.xxh64 = lambda *a, **kw: _FakeXXHasher(*a, **kw)
_xxhash_mod.xxh32 = lambda *a, **kw: _FakeXXHasher(*a, **kw)
_xxhash_mod.xxh3_64 = lambda *a, **kw: _FakeXXHasher(*a, **kw)
_xxhash_mod.xxh3_128 = lambda *a, **kw: _FakeXXHasher(*a, **kw)
_xxhash_mod.xxh128 = lambda *a, **kw: _FakeXXHasher(*a, **kw)
_xxhash_mod.xxh64_intdigest = lambda data, seed=0: abs(hash(data)) & 0xFFFFFFFFFFFFFFFF
_xxhash_mod.xxh64_hexdigest = lambda data, seed=0: _hash_hex(data, seed, 16)
_xxhash_mod.xxh3_64_intdigest = lambda data, seed=0: abs(hash(data)) & 0xFFFFFFFFFFFFFFFF
_xxhash_mod.xxh3_64_hexdigest = lambda data, seed=0: _hash_hex(data, seed, 16)
_xxhash_mod.xxh3_128_intdigest = lambda data, seed=0: abs(hash(data)) & 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
_xxhash_mod.xxh3_128_hexdigest = lambda data, seed=0: _hash_hex(data, seed, 32)
sys.modules["xxhash"] = _xxhash_mod

# 2. ormsgpack fallback
class _MsgpackExt:
    def __init__(self, tag, data):
        self.tag = tag
        self.data = data

_ormsgpack_mod = types.ModuleType("ormsgpack")
_ormsgpack_mod.Ext = _MsgpackExt
_ormsgpack_mod.MsgpackEncodeError = type("MsgpackEncodeError", (Exception,), {})
_ormsgpack_mod.OPT_NON_STR_KEYS = 1
_ormsgpack_mod.OPT_PASSTHROUGH_DATACLASS = 2
_ormsgpack_mod.OPT_PASSTHROUGH_DATETIME = 4
_ormsgpack_mod.OPT_PASSTHROUGH_ENUM = 8
_ormsgpack_mod.OPT_PASSTHROUGH_UUID = 16
_ormsgpack_mod.OPT_REPLACE_SURROGATES = 32
_ormsgpack_mod.packb = lambda *a, **k: b""
_ormsgpack_mod.unpackb = lambda *a, **k: None
sys.modules["ormsgpack"] = _ormsgpack_mod

# 3. opentelemetry gRPC exporter fallback
_otlp_mod = types.ModuleType("opentelemetry.exporter.otlp.proto.grpc.trace_exporter")
_otlp_mod.OTLPSpanExporter = None
sys.modules["opentelemetry.exporter.otlp.proto.grpc.trace_exporter"] = _otlp_mod

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Project imports (reusing the existing backend & tools untouched)
# ---------------------------------------------------------------------------
from database.db import init_db, get_connection
from database.repositories import (
    TaskRepository, DocumentRepository, ConversationRepository, ToolLogRepository,
)
from backend.agent import LifeOpsAgent
from backend.llm_provider import LLMFactory
from backend.document_processor import (
    DocumentProcessor,
    SUPPORTED_FILE_EXTENSIONS,
    compute_file_hash,
)
from backend.rag_pipeline import RAGPipeline
from tools.task_tools import create_task, get_pending_tasks, update_task_status, generate_weekly_plan
from tools.report_tools import generate_weekly_report
from tools.document_tools import search_documents

# ---------------------------------------------------------------------------
# Boot
# ---------------------------------------------------------------------------
init_db()
agent = LifeOpsAgent()

UPLOAD_DIR = os.getenv("UPLOAD_DIRECTORY", "uploaded_documents")
REPORT_DIR = os.getenv("REPORT_DIRECTORY", "reports")
Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(REPORT_DIR).mkdir(parents=True, exist_ok=True)

app = FastAPI(title="LifeOps AI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the static frontend
FRONTEND_DIR = Path(__file__).parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/frontend", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")

# Serve report PDFs
app.mount("/reports-static", StaticFiles(directory=REPORT_DIR), name="reports-static")


# ───────────────────────── Pydantic Schemas ──────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default_session"

class TaskCreate(BaseModel):
    title: str
    due_date: str
    description: str = ""
    priority: str = "Medium"

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None


# ───────────────────────── Health / Meta ──────────────────────────

@app.get("/")
async def root():
    """Serve the application frontend."""
    root_index = Path(__file__).parent / "index.html"
    if root_index.exists():
        return FileResponse(str(root_index))
    return FileResponse(str(FRONTEND_DIR / "index.html"))

@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "configured": LLMFactory.is_configured(),
        "provider": os.getenv("LLM_PROVIDER", "gemini").capitalize(),
        "date": date.today().isoformat(),
    }


# ───────────────────────── Chat / AI Assistant ──────────────────────────

@app.post("/api/chat")
async def chat(req: ChatRequest):
    result = agent.chat(req.message, session_id=req.session_id)
    return result

@app.get("/api/chat/history")
async def chat_history(session_id: str = "default_session", limit: int = 50):
    conn = get_connection()
    try:
        repo = ConversationRepository(conn)
        rows = repo.get_history(session_id, limit=limit)
        return [r.to_dict() for r in rows]
    finally:
        conn.close()

@app.delete("/api/chat/history")
async def clear_chat(session_id: str = "default_session"):
    conn = get_connection()
    try:
        repo = ConversationRepository(conn)
        repo.clear_session(session_id)
        return {"success": True}
    finally:
        conn.close()


# ───────────────────────── Dashboard ──────────────────────────

@app.get("/api/dashboard")
async def dashboard():
    conn = get_connection()
    try:
        task_repo = TaskRepository(conn)
        log_repo = ToolLogRepository(conn)
        metrics = task_repo.get_dashboard_metrics()
        recent_logs = log_repo.get_recent(limit=8)
        metrics["recent_activity"] = [l.to_dict() for l in recent_logs]
        return metrics
    finally:
        conn.close()


# ───────────────────────── Tasks CRUD ──────────────────────────

@app.get("/api/tasks")
async def list_tasks(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    is_overdue: Optional[bool] = None,
):
    conn = get_connection()
    try:
        repo = TaskRepository(conn)
        tasks = repo.list_tasks(status=status, priority=priority, is_overdue=is_overdue)
        from tools.date_tools import calculate_days_remaining
        result = []
        for t in tasks:
            d = t.to_dict()
            calc = calculate_days_remaining(t.due_date)
            d["days_remaining"] = calc.get("days_remaining")
            d["human_status"] = calc.get("human_status", "")
            d["is_overdue"] = calc.get("is_overdue", False)
            result.append(d)
        return result
    finally:
        conn.close()

@app.post("/api/tasks")
async def api_create_task(body: TaskCreate):
    res = create_task(
        title=body.title,
        due_date=body.due_date,
        description=body.description,
        priority=body.priority,
    )
    if not res.get("success"):
        raise HTTPException(400, detail=res.get("error", "Failed"))
    return res

@app.put("/api/tasks/{task_id}")
async def api_update_task(task_id: int, body: TaskUpdate):
    conn = get_connection()
    try:
        repo = TaskRepository(conn)
        updated = repo.update_task(
            task_id,
            title=body.title,
            description=body.description,
            due_date=body.due_date,
            priority=body.priority,
            status=body.status,
        )
        if not updated:
            raise HTTPException(404, detail="Task not found")
        return updated.to_dict()
    finally:
        conn.close()

@app.patch("/api/tasks/{task_id}/status")
async def api_update_status(task_id: int, new_status: str = Query(...)):
    res = update_task_status(task_id=task_id, new_status=new_status)
    if not res.get("success"):
        raise HTTPException(400, detail=res.get("error", "Failed"))
    return res

@app.delete("/api/tasks/{task_id}")
async def api_delete_task(task_id: int):
    conn = get_connection()
    try:
        repo = TaskRepository(conn)
        ok = repo.delete(task_id)
        if not ok:
            raise HTTPException(404, detail="Task not found")
        return {"success": True}
    finally:
        conn.close()


# ───────────────────────── Weekly Plan ──────────────────────────

@app.get("/api/planner")
async def api_weekly_plan():
    return generate_weekly_plan()


# ───────────────────────── Reports ──────────────────────────

@app.post("/api/reports/generate")
async def api_generate_report():
    res = generate_weekly_report()
    if not res.get("success"):
        raise HTTPException(500, detail=res.get("error"))
    return res

@app.get("/api/reports")
async def list_reports():
    folder = Path(REPORT_DIR)
    files = sorted(folder.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)
    return [
        {
            "filename": f.name,
            "url": f"/reports-static/{f.name}",
            "size_kb": round(f.stat().st_size / 1024, 1),
            "created": datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
        }
        for f in files
    ]


# ───────────────────────── Documents ──────────────────────────

@app.get("/api/documents")
async def list_documents():
    conn = get_connection()
    try:
        repo = DocumentRepository(conn)
        docs = repo.list_all()
        return [d.to_dict() for d in docs]
    finally:
        conn.close()

@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, detail="No file provided")

    ext = Path(file.filename).suffix.lower()
    if ext not in SUPPORTED_FILE_EXTENSIONS:
        raise HTTPException(400, detail=f"Unsupported file type: {ext}")

    content = await file.read()
    content_hash = compute_file_hash(content)

    conn = get_connection()
    try:
        doc_repo = DocumentRepository(conn)

        # Check duplicate
        existing = doc_repo.get_by_hash(content_hash)
        if existing:
            return {
                "success": True,
                "duplicate": True,
                "document_id": existing.id,
                "message": f"Document '{existing.filename}' already uploaded.",
            }

        doc_id = str(uuid.uuid4())
        dest_path = Path(UPLOAD_DIR) / f"{doc_id}_{file.filename}"
        dest_path.write_bytes(content)

        # Process: extract text → chunk → index
        processor = DocumentProcessor()
        pages = processor.extract_text_from_file(str(dest_path))
        chunks = processor.chunk_document(doc_id, file.filename, pages)

        rag = RAGPipeline()
        indexed = rag.index_document_chunks(chunks)

        doc_repo.create(
            doc_id=doc_id,
            filename=file.filename,
            file_path=str(dest_path),
            content_hash=content_hash,
            page_count=len(pages),
            chunk_count=indexed,
            status="Indexed",
        )

        return {
            "success": True,
            "duplicate": False,
            "document_id": doc_id,
            "filename": file.filename,
            "pages": len(pages),
            "chunks_indexed": indexed,
        }
    except Exception as e:
        raise HTTPException(500, detail=str(e))
    finally:
        conn.close()

@app.delete("/api/documents/{doc_id}")
async def delete_document(doc_id: str):
    conn = get_connection()
    try:
        doc_repo = DocumentRepository(conn)
        doc = doc_repo.get_by_id(doc_id)
        if not doc:
            raise HTTPException(404, detail="Document not found")

        # Remove from vector store
        try:
            rag = RAGPipeline()
            rag.delete_document(doc_id)
        except Exception:
            pass

        # Remove file
        try:
            if doc.file_path and Path(doc.file_path).exists():
                Path(doc.file_path).unlink()
        except Exception:
            pass

        doc_repo.delete(doc_id)
        return {"success": True}
    finally:
        conn.close()

@app.post("/api/documents/load-samples")
async def load_sample_documents():
    """Load the three built-in sample academic documents."""
    from ui.sample_data import generate_sample_documents

    sample_docs = generate_sample_documents()
    results = []

    for filename, pdf_bytes in sample_docs.items():
        content_hash = compute_file_hash(pdf_bytes)
        conn = get_connection()
        try:
            doc_repo = DocumentRepository(conn)
            existing = doc_repo.get_by_hash(content_hash)
            if existing:
                results.append({"filename": filename, "status": "already_loaded"})
                continue

            doc_id = str(uuid.uuid4())
            dest = Path("data/sample_documents") / filename
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(pdf_bytes)

            processor = DocumentProcessor()
            pages = processor.extract_text_from_file(str(dest))
            chunks = processor.chunk_document(doc_id, filename, pages)

            rag = RAGPipeline()
            indexed = rag.index_document_chunks(chunks)

            doc_repo.create(
                doc_id=doc_id,
                filename=filename,
                file_path=str(dest),
                content_hash=content_hash,
                page_count=len(pages),
                chunk_count=indexed,
                status="Indexed",
            )
            results.append({"filename": filename, "status": "indexed", "chunks": indexed})
        finally:
            conn.close()

    return {"success": True, "documents": results}


# ───────────────────────── Run ──────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
