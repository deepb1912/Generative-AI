"""Automated tests for database layer and SQLite repositories."""

import sqlite3
import pytest
from datetime import date, timedelta

from database.db import init_db
from database.repositories import (
    DocumentRepository,
    TaskRepository,
    ConversationRepository,
    ToolLogRepository,
)


@pytest.fixture
def db_conn():
    """Create an isolated in-memory SQLite database for testing."""
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    
    # Initialize schema
    conn.executescript("""
        CREATE TABLE documents (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            uploaded_at TEXT NOT NULL,
            processing_status TEXT NOT NULL DEFAULT 'Uploaded',
            content_hash TEXT NOT NULL,
            page_count INTEGER NOT NULL DEFAULT 0,
            chunk_count INTEGER NOT NULL DEFAULT 0,
            error_message TEXT
        );

        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            due_date TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Pending',
            source_document_id TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (source_document_id) REFERENCES documents(id) ON DELETE SET NULL
        );

        CREATE TABLE conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            user_message TEXT NOT NULL,
            assistant_message TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE tool_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            tool_name TEXT NOT NULL,
            input_summary TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Success',
            output_summary TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
    """)
    yield conn
    conn.close()


def test_document_repository(db_conn):
    repo = DocumentRepository(db_conn)

    # 1. Create document
    doc = repo.create(
        doc_id="doc_123",
        filename="timetable.pdf",
        file_path="/path/to/timetable.pdf",
        content_hash="abc123hash",
        page_count=2,
        chunk_count=6,
        status="Uploaded"
    )
    assert doc.id == "doc_123"
    assert doc.processing_status == "Uploaded"

    # 2. Get by hash (duplicate detection)
    found_hash = repo.get_by_hash("abc123hash")
    assert found_hash is not None
    assert found_hash.id == "doc_123"

    # 3. Update status
    updated = repo.update_status("doc_123", "Indexed", chunk_count=8)
    assert updated.processing_status == "Indexed"
    assert updated.chunk_count == 8

    # 4. List all
    all_docs = repo.list_all()
    assert len(all_docs) == 1

    # 5. Delete document
    deleted = repo.delete("doc_123")
    assert deleted is True
    assert repo.get_by_id("doc_123") is None


def test_task_repository(db_conn):
    repo = TaskRepository(db_conn)
    today = date.today()

    # 1. Create tasks: one pending, one overdue, one completed
    task1 = repo.create(
        title="Submit CS Assignment",
        due_date=today + timedelta(days=3),
        description="Module 3 exercises",
        priority="High",
        status="Pending"
    )
    task2 = repo.create(
        title="Pay Semester Fees",
        due_date=today - timedelta(days=2),
        description="Challan copy required",
        priority="Urgent",
        status="Pending"
    )
    task3 = repo.create(
        title="Register for Hackathon",
        due_date=today + timedelta(days=10),
        description="Team registration",
        priority="Low",
        status="Completed"
    )

    assert task1.id is not None
    assert task2.id is not None
    assert task3.id is not None

    # 2. List pending
    pending = repo.list_tasks(status="Pending")
    assert len(pending) == 2

    # 3. List overdue
    overdue = repo.list_tasks(is_overdue=True)
    assert len(overdue) == 1
    assert overdue[0].id == task2.id

    # 4. List due in 7 days
    next_7 = repo.list_tasks(due_within_days=7)
    assert len(next_7) == 1
    assert next_7[0].id == task1.id

    # 5. Update status
    repo.update_status(task1.id, "Completed")
    assert repo.get_by_id(task1.id).status == "Completed"

    # 6. Dashboard metrics
    metrics = repo.get_dashboard_metrics()
    assert metrics["total_tasks"] == 3
    assert metrics["pending_tasks"] == 1
    assert metrics["completed_tasks"] == 2
    assert metrics["overdue_tasks"] == 1

    # 7. Delete task
    assert repo.delete(task3.id) is True
    assert repo.get_by_id(task3.id) is None


def test_conversation_and_tool_logs(db_conn):
    conv_repo = ConversationRepository(db_conn)
    log_repo = ToolLogRepository(db_conn)

    # Conversation history
    conv = conv_repo.add("sess_1", "What is my next exam?", "Your exam is on Dec 1st.")
    assert conv.id is not None
    history = conv_repo.get_history("sess_1")
    assert len(history) == 1
    assert history[0].user_message == "What is my next exam?"

    # Tool log
    log_entry = log_repo.log(
        tool_name="search_documents",
        input_summary="query='exam timetable'",
        output_summary="Found 3 chunks",
        status="Success",
        session_id="sess_1"
    )
    assert log_entry.id is not None
    logs = log_repo.get_recent(5)
    assert len(logs) == 1
    assert logs[0].tool_name == "search_documents"
