"""Tool registrations and LangChain tool schemas for LifeOps AI agent."""

from typing import Optional
from langchain_core.tools import tool

from tools.date_tools import calculate_days_remaining, parse_date_string
from tools.task_tools import create_task, get_pending_tasks, update_task_status, generate_weekly_plan
from tools.document_tools import search_documents, extract_deadlines
from tools.report_tools import generate_weekly_report


@tool
def tool_search_documents(query: str, document_filter: Optional[str] = None) -> str:
    """Search uploaded documents using the RAG retrieval system. Returns relevant excerpts with document names and page numbers."""
    res = search_documents(query=query, document_filter=document_filter)
    if not res["success"]:
        return f"Error: {res.get('error', 'Unknown retrieval error')}"
    if not res["has_results"]:
        return "I could not find any relevant information in your uploaded documents for this query."
    return res["formatted_context"]


@tool
def tool_calculate_days_remaining(due_date: str) -> str:
    """Calculate the exact number of days remaining until a deadline from the real current date. Input can be ISO date (YYYY-MM-DD) or natural date (e.g., '20 November')."""
    res = calculate_days_remaining(due_date=due_date)
    if not res["success"]:
        return f"Error: {res.get('error')}"
    return f"Deadline: {res['due_date']}. Status: {res['human_status']} (Days remaining: {res['days_remaining']}). Current date: {res['current_date']}."


@tool
def tool_create_task(title: str, due_date: str, description: str = "", priority: str = "Medium") -> str:
    """Create a persistent task in SQLite. Inputs: title (required), due_date (e.g. YYYY-MM-DD or '20 November'), description, priority ('Low', 'Medium', 'High', 'Urgent')."""
    res = create_task(title=title, due_date=due_date, description=description, priority=priority)
    if not res["success"]:
        return f"Error: {res.get('error')}"
    return f"Task #{res['task_id']} '{res['title']}' created successfully for {res['due_date']} ({res['human_status']}, Priority: {res['priority']})."


@tool
def tool_get_pending_tasks(priority: Optional[str] = None, is_overdue: Optional[bool] = None) -> str:
    """Retrieve active pending and in-progress tasks from the database. Optional filters: priority ('Low','Medium','High','Urgent'), is_overdue (True/False)."""
    res = get_pending_tasks(priority=priority, is_overdue=is_overdue)
    if not res["success"]:
        return f"Error: {res.get('error')}"
    if res["count"] == 0:
        return "You currently have no pending tasks."
    
    lines = [f"Found {res['count']} active task(s):"]
    for t in res["tasks"]:
        lines.append(f"- #{t['id']}: '{t['title']}' (Due: {t['due_date']}, {t['human_status']}, Priority: {t['priority']}, Status: {t['status']})")
    return "\n".join(lines)


@tool
def tool_update_task_status(task_id: int, new_status: str) -> str:
    """Update a task's status in the database. Inputs: task_id (integer), new_status ('Pending', 'In Progress', 'Completed')."""
    res = update_task_status(task_id=task_id, new_status=new_status)
    if not res["success"]:
        return f"Error: {res.get('error')}"
    return res["message"]


@tool
def tool_extract_deadlines(query: str = "deadlines exams assignment due fees", document_filter: Optional[str] = None) -> str:
    """Identify and extract deadlines from uploaded documents for user review before adding as tasks."""
    res = extract_deadlines(query=query, document_filter=document_filter)
    if not res["success"]:
        return f"Error: {res.get('error')}"
    if res["count"] == 0:
        return res["message"]
    
    lines = [f"Found {res['count']} potential deadline(s) for review:"]
    for d in res["deadlines"]:
        lines.append(f"- {d['event']} on {d['due_date']} ({d['human_status']}) [Source: {d['source_document']}, Page {d['page_number']}]")
    lines.append("\nPlease review these deadlines. Would you like me to add any of them to your task list?")
    return "\n".join(lines)


@tool
def tool_generate_weekly_plan() -> str:
    """Create a structured weekly plan based on actual pending tasks in SQLite, organized by day of week and urgency."""
    res = generate_weekly_plan()
    if not res["success"]:
        return f"Error: {res.get('error')}"
    if res["total_pending_tasks"] == 0:
        return "You have no pending tasks in your database to plan for. Enjoy your free time!"

    lines = [f"Weekly Plan (Current Date: {res['current_date']}):"]
    lines.append(f"Total Pending Tasks: {res['total_pending_tasks']} | Overdue: {res['overdue_count']}")
    
    if res["overdue_count"] > 0:
        lines.append("\n⚠️ OVERDUE TASKS (Priority Attention):")
        for o in res["overdue_tasks"]:
            lines.append(f"  - #{o['id']}: {o['title']} (Due: {o['due_date']}, {o['human_status']})")

    lines.append("\n📅 Daily Schedule for Upcoming 7 Days:")
    for day, tasks in res["schedule"].items():
        if tasks:
            lines.append(f"• {day}:")
            for t in tasks:
                lines.append(f"   - #{t['id']}: {t['title']} [Priority: {t['priority']}]")
        else:
            lines.append(f"• {day}: No tasks scheduled")

    return "\n".join(lines)


@tool
def tool_generate_weekly_report() -> str:
    """Generate a downloadable PDF report containing completed, pending, and overdue tasks and statistics."""
    res = generate_weekly_report()
    if not res["success"]:
        return f"Error: {res.get('error')}"
    return f"Weekly Report PDF generated successfully: '{res['filename']}'. Total tasks: {res['total_tasks']} (Pending: {res['pending_count']}, Completed: {res['completed_count']}, Overdue: {res['overdue_count']})."


# List of all available LangChain tools
ALL_TOOLS = [
    tool_search_documents,
    tool_calculate_days_remaining,
    tool_create_task,
    tool_get_pending_tasks,
    tool_update_task_status,
    tool_extract_deadlines,
    tool_generate_weekly_plan,
    tool_generate_weekly_report
]
