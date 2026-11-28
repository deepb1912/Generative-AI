"""Automated unit tests for LifeOps AI tools."""

import os
import shutil
import tempfile
import pytest
from datetime import date, timedelta
from pathlib import Path

from tools.date_tools import calculate_days_remaining, parse_date_string
from tools.task_tools import create_task, get_pending_tasks, update_task_status, generate_weekly_plan
from tools.report_tools import generate_weekly_report
from tools.document_tools import search_documents, extract_deadlines
from tools import ALL_TOOLS


@pytest.fixture
def temp_env():
    d = tempfile.mkdtemp()
    db_file = os.path.join(d, "test_tools.db")
    
    # Initialize SQLite schema
    from database.db import init_db
    init_db(db_file)

    yield {"temp_dir": d, "db_file": db_file}
    shutil.rmtree(d, ignore_errors=True)


def test_date_calculation():
    today = date.today()
    future = (today + timedelta(days=5)).isoformat()
    past = (today - timedelta(days=3)).isoformat()

    # 1. Future date
    res_future = calculate_days_remaining(future)
    assert res_future["success"] is True
    assert res_future["days_remaining"] == 5
    assert res_future["is_overdue"] is False

    # 2. Past date
    res_past = calculate_days_remaining(past)
    assert res_past["success"] is True
    assert res_past["days_remaining"] == -3
    assert res_past["is_overdue"] is True

    # 3. Today
    res_today = calculate_days_remaining(today.isoformat())
    assert res_today["days_remaining"] == 0
    assert res_today["is_today"] is True

    # 4. Natural language date parsing
    parsed = parse_date_string("20 November 2026")
    assert parsed.year == 2026
    assert parsed.month == 11
    assert parsed.day == 20

    # 5. Invalid date
    res_invalid = calculate_days_remaining("invalid-date-xyz")
    assert res_invalid["success"] is False
    assert "error" in res_invalid


def test_task_tools(temp_env):
    db_file = temp_env["db_file"]

    # 1. Create task
    res = create_task(
        title="Complete AI Project Demo",
        due_date="2026-11-20",
        description="Finish all 6 modules",
        priority="Urgent",
        db_path=db_file
    )
    assert res["success"] is True
    task_id = res["task_id"]
    assert task_id is not None
    assert res["title"] == "Complete AI Project Demo"

    # 2. Empty title validation
    err_title = create_task(title="", due_date="2026-11-20", db_path=db_file)
    assert err_title["success"] is False

    # 3. Invalid date validation
    err_date = create_task(title="Test", due_date="invalid", db_path=db_file)
    assert err_date["success"] is False

    # 4. Get pending tasks
    pending = get_pending_tasks(db_path=db_file)
    assert pending["success"] is True
    assert pending["count"] >= 1

    # 5. Update task status
    upd = update_task_status(task_id=task_id, new_status="Completed", db_path=db_file)
    assert upd["success"] is True
    assert upd["new_status"] == "Completed"

    # 6. Update invalid task ID
    upd_inv = update_task_status(task_id=9999, new_status="Completed", db_path=db_file)
    assert upd_inv["success"] is False

    # 7. Update with invalid status string
    upd_bad = update_task_status(task_id=task_id, new_status="UnknownStatus", db_path=db_file)
    assert upd_bad["success"] is False


def test_weekly_plan_and_report_generation(temp_env):
    db_file = temp_env["db_file"]
    temp_dir = temp_env["temp_dir"]

    # Add a couple of active tasks
    create_task("Prepare Presentation Slides", due_date="tomorrow", priority="High", db_path=db_file)
    create_task("Study RAG Architecture", due_date="2026-11-22", priority="Medium", db_path=db_file)

    # 1. Weekly plan
    plan = generate_weekly_plan(db_path=db_file)
    assert plan["success"] is True
    assert plan["total_pending_tasks"] >= 2
    assert "schedule" in plan

    # 2. PDF Report Generation with ReportLab
    report = generate_weekly_report(output_dir=temp_dir, db_path=db_file)
    assert report["success"] is True
    assert report["filename"].endswith(".pdf")
    assert os.path.exists(report["file_path"])
    assert os.path.getsize(report["file_path"]) > 1000


def test_langchain_tools_metadata():
    assert len(ALL_TOOLS) == 8
    tool_names = [t.name for t in ALL_TOOLS]
    assert "tool_search_documents" in tool_names
    assert "tool_calculate_days_remaining" in tool_names
    assert "tool_create_task" in tool_names
    assert "tool_get_pending_tasks" in tool_names
    assert "tool_update_task_status" in tool_names
    assert "tool_extract_deadlines" in tool_names
    assert "tool_generate_weekly_plan" in tool_names
    assert "tool_generate_weekly_report" in tool_names
