"""Task management tools for LifeOps AI agent."""

from datetime import date, datetime, timedelta
from typing import Dict, Any, List, Optional
import json

from database.db import get_connection
from database.repositories import TaskRepository, ToolLogRepository
from tools.date_tools import parse_date_string, calculate_days_remaining


def create_task(title: str, due_date: str, description: str = "",
                priority: str = "Medium", source_document_id: str = None,
                session_id: str = None, db_path: str = None) -> Dict[str, Any]:
    """
    Creates a new administration or academic task in the SQLite database.
    
    Inputs:
    - title: Clear title of the task (e.g. 'Submit CS Assignment 3')
    - due_date: Due date string (e.g. '2026-11-20', '20 November')
    - description: Optional additional details or instructions
    - priority: Priority level ('Low', 'Medium', 'High', 'Urgent')
    - source_document_id: Optional ID of the document this task originated from
    """
    if not title or not title.strip():
        return {"success": False, "error": "Task title cannot be empty."}

    valid_priorities = ["Low", "Medium", "High", "Urgent"]
    priority_formatted = priority.strip().capitalize() if priority else "Medium"
    if priority_formatted not in valid_priorities:
        priority_formatted = "Medium"

    try:
        parsed_due = parse_date_string(due_date)
    except Exception as e:
        return {"success": False, "error": f"Invalid due date: {str(e)}"}

    conn = get_connection(db_path)
    try:
        task_repo = TaskRepository(conn)
        log_repo = ToolLogRepository(conn)

        task = task_repo.create(
            title=title.strip(),
            due_date=parsed_due,
            description=description.strip() if description else "",
            priority=priority_formatted,
            status="Pending",
            source_document_id=source_document_id
        )

        date_calc = calculate_days_remaining(parsed_due)
        result_data = {
            "success": True,
            "task_id": task.id,
            "title": task.title,
            "due_date": task.due_date,
            "priority": task.priority,
            "status": task.status,
            "days_remaining": date_calc["days_remaining"],
            "human_status": date_calc["human_status"],
            "message": f"Task #{task.id} '{task.title}' created successfully for {task.due_date} ({date_calc['human_status']})."
        }

        log_repo.log(
            tool_name="create_task",
            input_summary=f"title='{title}', due_date='{due_date}', priority='{priority}'",
            output_summary=f"Created Task #{task.id}",
            status="Success",
            session_id=session_id
        )
        return result_data
    except Exception as e:
        return {"success": False, "error": f"Database error creating task: {str(e)}"}
    finally:
        conn.close()


def get_pending_tasks(priority: Optional[str] = None, is_overdue: Optional[bool] = None,
                      due_within_days: Optional[int] = None, session_id: str = None,
                      db_path: str = None) -> Dict[str, Any]:
    """
    Retrieves active pending and in-progress tasks from the SQLite database.
    """
    conn = get_connection(db_path)
    try:
        task_repo = TaskRepository(conn)
        log_repo = ToolLogRepository(conn)

        # Get all non-completed tasks
        all_active = task_repo.list_tasks(is_overdue=is_overdue, priority=priority, due_within_days=due_within_days)
        active_tasks = [t for t in all_active if t.status != "Completed"]

        tasks_list = []
        for t in active_tasks:
            calc = calculate_days_remaining(t.due_date)
            tasks_list.append({
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "due_date": t.due_date,
                "priority": t.priority,
                "status": t.status,
                "source_document_name": t.source_document_name,
                "days_remaining": calc["days_remaining"],
                "human_status": calc["human_status"],
                "is_overdue": calc["is_overdue"]
            })

        log_repo.log(
            tool_name="get_pending_tasks",
            input_summary=f"priority={priority}, overdue={is_overdue}, within_days={due_within_days}",
            output_summary=f"Retrieved {len(tasks_list)} active tasks",
            status="Success",
            session_id=session_id
        )

        return {
            "success": True,
            "count": len(tasks_list),
            "tasks": tasks_list
        }
    except Exception as e:
        return {"success": False, "error": f"Error retrieving tasks: {str(e)}"}
    finally:
        conn.close()


def update_task_status(task_id: int, new_status: str, session_id: str = None,
                       db_path: str = None) -> Dict[str, Any]:
    """
    Updates the status of an existing task (Pending, In Progress, Completed).
    """
    valid_statuses = ["Pending", "In Progress", "Completed"]
    formatted_status = None
    for s in valid_statuses:
        if s.lower() == str(new_status).strip().lower():
            formatted_status = s
            break

    if not formatted_status:
        return {"success": False, "error": f"Invalid status '{new_status}'. Allowed: Pending, In Progress, Completed."}

    conn = get_connection(db_path)
    try:
        task_repo = TaskRepository(conn)
        log_repo = ToolLogRepository(conn)

        existing = task_repo.get_by_id(task_id)
        if not existing:
            return {"success": False, "error": f"Task #{task_id} does not exist in the database."}

        updated = task_repo.update_status(task_id, formatted_status)

        log_repo.log(
            tool_name="update_task_status",
            input_summary=f"task_id={task_id}, new_status='{formatted_status}'",
            output_summary=f"Task #{task_id} updated to {formatted_status}",
            status="Success",
            session_id=session_id
        )

        return {
            "success": True,
            "task_id": task_id,
            "title": updated.title,
            "old_status": existing.status,
            "new_status": updated.status,
            "message": f"Task #{task_id} ('{updated.title}') status updated from '{existing.status}' to '{updated.status}'."
        }
    except Exception as e:
        return {"success": False, "error": f"Error updating task: {str(e)}"}
    finally:
        conn.close()


def generate_weekly_plan(session_id: str = None, db_path: str = None) -> Dict[str, Any]:
    """
    Generates a structured weekly plan based strictly on actual pending tasks in SQLite.
    """
    tasks_res = get_pending_tasks(db_path=db_path)
    if not tasks_res["success"]:
        return tasks_res

    tasks = tasks_res["tasks"]
    today = date.today()

    overdue = [t for t in tasks if t["is_overdue"]]
    due_this_week = [t for t in tasks if not t["is_overdue"] and t["days_remaining"] <= 7]
    future = [t for t in tasks if not t["is_overdue"] and t["days_remaining"] > 7]

    # Map tasks to weekdays
    schedule: Dict[str, List[Dict[str, Any]]] = {}
    weekday_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    for i in range(7):
        day_date = today + timedelta(days=i)
        day_str = day_date.isoformat()
        day_name = day_date.strftime("%A")
        label = f"{day_name} ({day_str})"
        schedule[label] = [t for t in tasks if t["due_date"] == day_str]

    return {
        "success": True,
        "current_date": today.isoformat(),
        "total_pending_tasks": len(tasks),
        "overdue_count": len(overdue),
        "overdue_tasks": overdue,
        "due_this_week_count": len(due_this_week),
        "due_this_week_tasks": due_this_week,
        "future_tasks_count": len(future),
        "schedule": schedule
    }
