"""Automated tests for LifeOps AI Agent and LangGraph orchestration."""

import os
import shutil
import tempfile
import pytest
from datetime import date, timedelta
import pymupdf

from database.db import init_db, get_connection
from database.repositories import TaskRepository, DocumentRepository, ConversationRepository
from backend.document_processor import DocumentProcessor
from backend.rag_pipeline import RAGPipeline
from backend.agent import LifeOpsAgent


@pytest.fixture
def agent_test_env():
    d = tempfile.mkdtemp()
    db_file = os.path.join(d, "agent_test.db")
    chroma_dir = os.path.join(d, "agent_chroma")
    
    # Initialize SQLite schema
    init_db(db_file)

    # Create and index a test document
    pdf_path = os.path.join(d, "exam_schedule.pdf")
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text(
        (50, 50),
        "College Examination Board Notice\n"
        "Course: CS401 Advanced Generative AI\n"
        "Final Examination Date: 18 December 2026\n"
        "Project Report Submission: 10 December 2026\n"
        "Exam Venue: Hall B, Ground Floor\n",
        fontsize=11
    )
    doc.save(pdf_path)
    doc.close()

    # Index into Chroma
    processor = DocumentProcessor()
    pages = processor.extract_text_from_file(pdf_path)
    chunks = processor.chunk_document("doc_cs401", "exam_schedule.pdf", pages)
    rag = RAGPipeline(persist_directory=chroma_dir)
    rag.index_document_chunks(chunks)

    # Point default DB path to this test DB
    import database.db
    old_db_path = database.db.DEFAULT_DB_PATH
    database.db.DEFAULT_DB_PATH = db_file

    import backend.rag_pipeline
    old_chroma_dir = backend.rag_pipeline.DEFAULT_CHROMA_DIR
    backend.rag_pipeline.DEFAULT_CHROMA_DIR = chroma_dir

    yield {"temp_dir": d, "db_file": db_file, "chroma_dir": chroma_dir}

    # Restore paths and clean up
    database.db.DEFAULT_DB_PATH = old_db_path
    backend.rag_pipeline.DEFAULT_CHROMA_DIR = old_chroma_dir
    shutil.rmtree(d, ignore_errors=True)


def test_agent_rag_question(agent_test_env):
    agent = LifeOpsAgent()
    res = agent.chat("When is the final examination for CS401?", session_id="test_sess_rag")

    assert "Searching documents..." in res["steps"]
    assert "18 December 2026" in res["answer"]
    assert "exam_schedule.pdf" in res["answer"]


def test_agent_multi_step_task_creation_and_date_calc(agent_test_env):
    agent = LifeOpsAgent()
    user_msg = "Create a task for my assignment due on 20 November 2026 and tell me how many days remain"
    res = agent.chat(user_msg, session_id="test_sess_multistep")

    assert "Creating task..." in res["steps"]
    assert "Calculating deadline..." in res["steps"]
    assert "Task Created Successfully" in res["answer"]
    assert "2026-11-20" in res["answer"]

    # Verify task exists in SQLite
    conn = get_connection(agent_test_env["db_file"])
    task_repo = TaskRepository(conn)
    tasks = task_repo.list_tasks()
    assert len(tasks) == 1
    assert "2026-11-20" in tasks[0].due_date
    conn.close()


def test_agent_pending_tasks_inspection(agent_test_env):
    # Add a task first so pending inspection finds it
    conn = get_connection(agent_test_env["db_file"])
    task_repo = TaskRepository(conn)
    task_repo.create("Review AI Lecture Notes", due_date=date.today() + timedelta(days=2))
    conn.close()

    agent = LifeOpsAgent()
    res = agent.chat("How many pending tasks do I have?", session_id="test_sess_tasks")
    assert "Checking pending tasks..." in res["steps"]
    assert "Found" in res["answer"]


def test_agent_weekly_plan(agent_test_env):
    agent = LifeOpsAgent()
    res = agent.chat("Prepare my weekly plan", session_id="test_sess_plan")
    assert "Generating weekly schedule..." in res["steps"]
    assert "Weekly Administration Plan" in res["answer"]


def test_agent_weekly_report(agent_test_env):
    agent = LifeOpsAgent()
    res = agent.chat("Generate a report of my completed work", session_id="test_sess_rep")
    assert "Generating PDF report..." in res["steps"]
    assert "LifeOps_Weekly_Report_" in res["answer"]


def test_agent_unsupported_question(agent_test_env):
    agent = LifeOpsAgent()
    res = agent.chat("What is the speed of light in deep space?", session_id="test_sess_unanswerable")
    assert "could not find" in res["answer"].lower()
