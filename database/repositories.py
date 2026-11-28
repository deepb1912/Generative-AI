"""SQLite Repository access layer for LifeOps AI."""

import sqlite3
from datetime import datetime, timezone, date, timedelta
from typing import List, Optional, Dict, Any

from database.models import Document, Task, Conversation, ToolLog


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()



class DocumentRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create(self, doc_id: str, filename: str, file_path: str, content_hash: str,
               page_count: int = 0, chunk_count: int = 0, status: str = "Uploaded") -> Document:
        uploaded_at = _now_iso()
        with self.conn:
            self.conn.execute("""
                INSERT INTO documents (id, filename, file_path, uploaded_at, processing_status, content_hash, page_count, chunk_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (doc_id, filename, file_path, uploaded_at, status, content_hash, page_count, chunk_count))
        return self.get_by_id(doc_id)

    def get_by_id(self, doc_id: str) -> Optional[Document]:
        cursor = self.conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
        row = cursor.fetchone()
        return Document.from_row(row)

    def get_by_hash(self, content_hash: str) -> Optional[Document]:
        cursor = self.conn.execute("SELECT * FROM documents WHERE content_hash = ?", (content_hash,))
        row = cursor.fetchone()
        return Document.from_row(row)

    def list_all(self) -> List[Document]:
        cursor = self.conn.execute("SELECT * FROM documents ORDER BY uploaded_at DESC")
        return [Document.from_row(row) for row in cursor.fetchall()]

    def update_status(self, doc_id: str, status: str, page_count: int = None,
                      chunk_count: int = None, error_message: str = None) -> Optional[Document]:
        doc = self.get_by_id(doc_id)
        if not doc:
            return None
        
        new_page_count = page_count if page_count is not None else doc.page_count
        new_chunk_count = chunk_count if chunk_count is not None else doc.chunk_count
        new_error = error_message if error_message is not None else doc.error_message

        with self.conn:
            self.conn.execute("""
                UPDATE documents
                SET processing_status = ?, page_count = ?, chunk_count = ?, error_message = ?
                WHERE id = ?
            """, (status, new_page_count, new_chunk_count, new_error, doc_id))
        return self.get_by_id(doc_id)

    def delete(self, doc_id: str) -> bool:
        doc = self.get_by_id(doc_id)
        if not doc:
            return False
        with self.conn:
            self.conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
        return True


class TaskRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create(self, title: str, due_date: Any, description: str = "",
               priority: str = "Medium", status: str = "Pending",
               source_document_id: str = None) -> Task:
        now_str = _now_iso()
        due_str = due_date.isoformat() if hasattr(due_date, "isoformat") else str(due_date).strip()

        with self.conn:
            cursor = self.conn.execute("""
                INSERT INTO tasks (title, description, due_date, priority, status, source_document_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (title.strip(), description.strip(), due_str, priority, status, source_document_id, now_str, now_str))
            task_id = cursor.lastrowid
        return self.get_by_id(task_id)

    def get_by_id(self, task_id: int) -> Optional[Task]:
        cursor = self.conn.execute("""
            SELECT t.*, d.filename as source_document_name
            FROM tasks t
            LEFT JOIN documents d ON t.source_document_id = d.id
            WHERE t.id = ?
        """, (task_id,))
        row = cursor.fetchone()
        return Task.from_row(row)

    def list_tasks(self, status: Optional[str] = None, priority: Optional[str] = None,
                   is_overdue: Optional[bool] = None, due_within_days: Optional[int] = None) -> List[Task]:
        today_str = date.today().isoformat()
        conditions = []
        params = []

        if status:
            conditions.append("t.status = ?")
            params.append(status)

        if priority:
            conditions.append("t.priority = ?")
            params.append(priority)

        if is_overdue is not None:
            if is_overdue:
                conditions.append("t.due_date < ? AND t.status != 'Completed'")
                params.append(today_str)
            else:
                conditions.append("(t.due_date >= ? OR t.status = 'Completed')")
                params.append(today_str)

        if due_within_days is not None:
            cutoff_str = (date.today() + timedelta(days=due_within_days)).isoformat()
            conditions.append("t.due_date >= ? AND t.due_date <= ? AND t.status != 'Completed'")
            params.extend([today_str, cutoff_str])

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        query = f"""
            SELECT t.*, d.filename as source_document_name
            FROM tasks t
            LEFT JOIN documents d ON t.source_document_id = d.id
            {where_clause}
            ORDER BY t.due_date ASC, t.id ASC
        """
        cursor = self.conn.execute(query, tuple(params))
        return [Task.from_row(row) for row in cursor.fetchall()]

    def update_status(self, task_id: int, new_status: str) -> Optional[Task]:
        task = self.get_by_id(task_id)
        if not task:
            return None
        now_str = _now_iso()
        with self.conn:
            self.conn.execute("""
                UPDATE tasks
                SET status = ?, updated_at = ?
                WHERE id = ?
            """, (new_status, now_str, task_id))
        return self.get_by_id(task_id)

    def update_task(self, task_id: int, title: str = None, description: str = None,
                    due_date: Any = None, priority: str = None, status: str = None) -> Optional[Task]:
        task = self.get_by_id(task_id)
        if not task:
            return None

        new_title = title.strip() if title is not None else task.title
        new_desc = description.strip() if description is not None else task.description
        new_due = (due_date.isoformat() if hasattr(due_date, "isoformat") else str(due_date)) if due_date is not None else task.due_date
        new_pri = priority if priority is not None else task.priority
        new_stat = status if status is not None else task.status
        now_str = _now_iso()

        with self.conn:
            self.conn.execute("""
                UPDATE tasks
                SET title = ?, description = ?, due_date = ?, priority = ?, status = ?, updated_at = ?
                WHERE id = ?
            """, (new_title, new_desc, new_due, new_pri, new_stat, now_str, task_id))
        return self.get_by_id(task_id)

    def delete(self, task_id: int) -> bool:
        task = self.get_by_id(task_id)
        if not task:
            return False
        with self.conn:
            self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return True

    def get_dashboard_metrics(self) -> Dict[str, Any]:
        today_str = date.today().isoformat()
        seven_days_later_str = (date.today() + timedelta(days=7)).isoformat()

        def scalar(sql, params=()):
            cur = self.conn.execute(sql, params)
            r = cur.fetchone()
            return r[0] if r else 0

        total_tasks = scalar("SELECT COUNT(*) FROM tasks")
        pending_tasks = scalar("SELECT COUNT(*) FROM tasks WHERE status = 'Pending'")
        in_progress_tasks = scalar("SELECT COUNT(*) FROM tasks WHERE status = 'In Progress'")
        completed_tasks = scalar("SELECT COUNT(*) FROM tasks WHERE status = 'Completed'")
        overdue_tasks = scalar("SELECT COUNT(*) FROM tasks WHERE due_date < ? AND status != 'Completed'", (today_str,))
        due_next_7_days = scalar(
            "SELECT COUNT(*) FROM tasks WHERE due_date >= ? AND due_date <= ? AND status != 'Completed'",
            (today_str, seven_days_later_str)
        )

        total_documents = scalar("SELECT COUNT(*) FROM documents")
        indexed_documents = scalar("SELECT COUNT(*) FROM documents WHERE processing_status = 'Indexed'")

        cursor = self.conn.execute("""
            SELECT t.*, d.filename as source_document_name
            FROM tasks t
            LEFT JOIN documents d ON t.source_document_id = d.id
            WHERE t.status != 'Completed'
            ORDER BY t.due_date ASC
            LIMIT 5
        """)
        upcoming = [Task.from_row(row).to_dict() for row in cursor.fetchall()]

        return {
            "total_documents": total_documents,
            "indexed_documents": indexed_documents,
            "total_tasks": total_tasks,
            "pending_tasks": pending_tasks,
            "in_progress_tasks": in_progress_tasks,
            "completed_tasks": completed_tasks,
            "overdue_tasks": overdue_tasks,
            "due_next_7_days": due_next_7_days,
            "upcoming_deadlines": upcoming
        }


class ConversationRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def add(self, session_id: str, user_message: str, assistant_message: str) -> Conversation:
        now_str = _now_iso()
        with self.conn:
            cursor = self.conn.execute("""
                INSERT INTO conversations (session_id, user_message, assistant_message, created_at)
                VALUES (?, ?, ?, ?)
            """, (session_id, user_message, assistant_message, now_str))
            conv_id = cursor.lastrowid
        cursor = self.conn.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,))
        return Conversation.from_row(cursor.fetchone())

    def get_history(self, session_id: str, limit: int = 50) -> List[Conversation]:
        cursor = self.conn.execute("""
            SELECT * FROM conversations
            WHERE session_id = ?
            ORDER BY created_at ASC
            LIMIT ?
        """, (session_id, limit))
        return [Conversation.from_row(row) for row in cursor.fetchall()]

    def clear_session(self, session_id: str):
        with self.conn:
            self.conn.execute("DELETE FROM conversations WHERE session_id = ?", (session_id,))


class ToolLogRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def log(self, tool_name: str, input_summary: str, output_summary: str,
            status: str = "Success", session_id: str = None) -> ToolLog:
        now_str = _now_iso()
        with self.conn:
            cursor = self.conn.execute("""
                INSERT INTO tool_logs (session_id, tool_name, input_summary, status, output_summary, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (session_id, tool_name, str(input_summary)[:1000], status, str(output_summary)[:2000], now_str))
            log_id = cursor.lastrowid
        cursor = self.conn.execute("SELECT * FROM tool_logs WHERE id = ?", (log_id,))
        return ToolLog.from_row(cursor.fetchone())

    def get_recent(self, limit: int = 20) -> List[ToolLog]:
        cursor = self.conn.execute("""
            SELECT * FROM tool_logs
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        return [ToolLog.from_row(row) for row in cursor.fetchall()]
