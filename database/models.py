"""Database entity definitions and data models for LifeOps AI.

Defines pure Python dataclasses for:
- Document: Metadata for uploaded files and indexing status.
- Task: Academic and personal administration tasks.
- Conversation: Chat history persistence.
- ToolLog: Audit log for AI agent tool invocations.
"""

from dataclasses import dataclass, asdict
from datetime import datetime, date
from typing import Optional, Dict, Any


@dataclass
class Document:
    """Uploaded document metadata."""
    id: str
    filename: str
    file_path: str
    content_hash: str
    uploaded_at: str
    processing_status: str = "Uploaded"  # Uploaded, Processing, Indexed, Failed
    page_count: int = 0
    chunk_count: int = 0
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_row(cls, row) -> Optional["Document"]:
        if row is None:
            return None
        return cls(
            id=row["id"],
            filename=row["filename"],
            file_path=row["file_path"],
            content_hash=row["content_hash"],
            uploaded_at=str(row["uploaded_at"]),
            processing_status=row["processing_status"],
            page_count=row["page_count"] or 0,
            chunk_count=row["chunk_count"] or 0,
            error_message=row["error_message"]
        )


@dataclass
class Task:
    """Personal administration tasks."""
    id: Optional[int]
    title: str
    description: str
    due_date: str  # YYYY-MM-DD
    priority: str = "Medium"  # Low, Medium, High, Urgent
    status: str = "Pending"  # Pending, In Progress, Completed
    source_document_id: Optional[str] = None
    source_document_name: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_row(cls, row) -> Optional["Task"]:
        if row is None:
            return None
        row_keys = row.keys() if hasattr(row, "keys") else []
        doc_name = row["source_document_name"] if "source_document_name" in row_keys else None
        return cls(
            id=row["id"],
            title=row["title"],
            description=row["description"] or "",
            due_date=str(row["due_date"]),
            priority=row["priority"] or "Medium",
            status=row["status"] or "Pending",
            source_document_id=row["source_document_id"],
            source_document_name=doc_name,
            created_at=str(row["created_at"]) if "created_at" in row_keys and row["created_at"] else None,
            updated_at=str(row["updated_at"]) if "updated_at" in row_keys and row["updated_at"] else None
        )


@dataclass
class Conversation:
    """Chat message history."""
    id: Optional[int]
    session_id: str
    user_message: str
    assistant_message: str
    created_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_row(cls, row) -> Optional["Conversation"]:
        if row is None:
            return None
        return cls(
            id=row["id"],
            session_id=row["session_id"],
            user_message=row["user_message"],
            assistant_message=row["assistant_message"],
            created_at=str(row["created_at"]) if row["created_at"] else None
        )


@dataclass
class ToolLog:
    """Audit log for agentic tool calls."""
    id: Optional[int]
    session_id: Optional[str]
    tool_name: str
    input_summary: str
    status: str = "Success"  # Success, Failed
    output_summary: str = ""
    created_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_row(cls, row) -> Optional["ToolLog"]:
        if row is None:
            return None
        return cls(
            id=row["id"],
            session_id=row["session_id"],
            tool_name=row["tool_name"],
            input_summary=row["input_summary"],
            status=row["status"] or "Success",
            output_summary=row["output_summary"] or "",
            created_at=str(row["created_at"]) if row["created_at"] else None
        )
