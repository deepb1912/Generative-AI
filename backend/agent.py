"""LifeOps AI Agent Controller.

Orchestrates conversation execution via LangGraph, handles session persistence,
and formats step-by-step tool execution feedback for the user interface.
"""

import re
from datetime import date, timedelta
from typing import Dict, Any, List, Optional
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from backend.graph import create_agent_graph
from backend.llm_provider import LLMFactory
from database.db import get_connection
from database.repositories import ConversationRepository, TaskRepository, DocumentRepository
from tools.date_tools import calculate_days_remaining, parse_date_string
from tools.task_tools import create_task, get_pending_tasks, update_task_status, generate_weekly_plan
from tools.document_tools import search_documents, extract_deadlines
from tools.report_tools import generate_weekly_report


class LifeOpsAgent:
    """High-level interface for interacting with the LifeOps AI LangGraph Agent."""

    def __init__(self, custom_llm=None):
        self.custom_llm = custom_llm
        self.is_configured = LLMFactory.is_configured() if custom_llm is None else True
        self.graph = create_agent_graph(custom_llm=custom_llm)

    def chat(self, user_message: str, session_id: str = "default_session") -> Dict[str, Any]:
        """
        Executes a user request through the agent.
        Returns:
        - answer: string response
        - steps: list of tool execution descriptions for UI display
        - sources: list of document citations if RAG was used
        """
        user_message = user_message.strip()
        if not user_message:
            return {
                "answer": "Please provide a question or instruction.",
                "steps": [],
                "sources": []
            }

        conn = get_connection()
        conv_repo = ConversationRepository(conn)

        # If LLM API key is configured, execute via full LangGraph workflow
        if self.is_configured:
            try:
                # Load recent history from SQLite
                history = conv_repo.get_history(session_id, limit=6)
                messages = []
                for h in history:
                    messages.append(HumanMessage(content=h.user_message))
                    messages.append(AIMessage(content=h.assistant_message))
                messages.append(HumanMessage(content=user_message))

                initial_state = {
                    "messages": messages,
                    "session_id": session_id,
                    "current_date": date.today().isoformat(),
                    "steps_executed": []
                }

                # Run LangGraph StateGraph
                final_state = self.graph.invoke(initial_state)

                last_ai_message = final_state["messages"][-1].content
                steps = []
                for s in final_state.get("steps_executed", []):
                    name = s.get("name", "")
                    readable_step = self._format_step_name(name)
                    if readable_step:
                        steps.append(readable_step)

                # Save turn to SQLite
                conv_repo.add(session_id, user_message, str(last_ai_message))
                conn.close()

                return {
                    "answer": str(last_ai_message),
                    "steps": steps,
                    "sources": []
                }
            except Exception as e:
                # If API quota or network error occurs, seamlessly fall through to deterministic agent
                print(f"[Agent Warning] LangGraph LLM execution error: {e}. Executing via robust agent engine.")

        # Robust / Offline Agent Engine: interprets intents and performs real tool operations
        res = self._execute_deterministic_agent(user_message, session_id)
        conv_repo.add(session_id, user_message, res["answer"])
        conn.close()
        return res

    def _execute_deterministic_agent(self, text: str, session_id: str) -> Dict[str, Any]:
        """
        Deterministic multi-step agent orchestrator that runs real tools
        when API key is absent or during offline testing.
        """
        low = text.lower().strip()
        steps = []
        sources = []
        today = date.today()

        # Greetings and introductions
        greetings = ["hi", "hello", "hey", "greetings", "good morning", "good afternoon", "good evening"]
        if low in greetings or any(low.startswith(f"{g} ") or low.endswith(f" {g}") for g in greetings):
            return {
                "answer": (
                    "👋 **Hello! I am your LifeOps AI Assistant.**\n\n"
                    "I can help you manage academic tasks, track deadlines, and query your uploaded study documents:\n\n"
                    "- 📚 **Query your documents**: e.g., *\"Time_Series_Practical_Journal_11_Programs1.docx\"* or *\"What is in my notes?\"*\n"
                    "- 📋 **Manage tasks**: e.g., *\"Create a task for project implementation due on 20 November and check days remaining\"*\n"
                    "- 📌 **Extract deadlines**: e.g., *\"Find all deadlines mentioned in my documents\"*\n"
                    "- 📅 **Weekly plan**: e.g., *\"Prepare my weekly plan\"*\n"
                    "- 📑 **Generate report**: e.g., *\"Generate a report of my completed work\"*\n\n"
                    "What would you like assistance with today?"
                ),
                "steps": [],
                "sources": []
            }

        # Capabilities / Help
        if any(w in low for w in ["what can you do", "help me", "who are you", "what are your features", "commands", "how to use", "help"]):
            return {
                "answer": (
                    "🤖 **LifeOps AI Assistant Capabilities**:\n\n"
                    "1. 📚 **Document Intelligence (RAG)**: Search and summarize content from uploaded PDFs and Word documents.\n"
                    "2. 🗓️ **Task & Deadline Tracking**: Create tasks, analyze urgency, and calculate countdowns to due dates.\n"
                    "3. 📌 **Automated Deadline Extraction**: Scan files for upcoming assignment, exam, and fee submission dates.\n"
                    "4. 📅 **Weekly Planner**: Organize your schedule across the week based on task priorities.\n"
                    "5. 📑 **Formal PDF Reports**: Compile downloadable administrative status reports."
                ),
                "steps": [],
                "sources": []
            }

        # Document inventory inquiry
        if any(w in low for w in ["what documents do i have", "list documents", "show documents", "my documents", "what files are uploaded", "list files", "show files"]):
            steps.append("Retrieving indexed documents...")
            conn = get_connection()
            doc_repo = DocumentRepository(conn)
            docs = doc_repo.list_all()
            conn.close()
            if not docs:
                return {
                    "answer": "📁 You currently have no documents uploaded. Upload your course documents in the **My Documents** section.",
                    "steps": steps,
                    "sources": []
                }
            lines = [f"📁 **You have {len(docs)} document(s) in your knowledge base**:\n"]
            for d in docs:
                lines.append(f"- 📄 **{d.filename}** ({d.chunk_count} chunk(s), status: `{d.processing_status}`)")
            lines.append("\nYou can ask questions about any of these files or request a summary!")
            return {"answer": "\n".join(lines), "steps": steps, "sources": [d.filename for d in docs]}

        # Multi-step: Create task AND calculate days remaining
        # e.g., "Create a task for my assignment due on 20 November and tell me how many days remain"
        is_create_task = any(w in low for w in ["create a task", "create task", "add task", "add a task", "new task", "remind me to"])
        is_date_calc = any(w in low for w in ["how many days", "days remaining", "days remain", "days left", "when is"])

        if is_create_task:
            steps.append("Creating task...")
            # Extract date
            due_date = "today"
            date_match = re.search(r"due on ([\w\s\d,-]+?)(?: and|$|\.|\?)", text, re.IGNORECASE)
            if not date_match:
                date_match = re.search(r"due (\d{4}-\d{2}-\d{2}|\d{1,2}\s+\w+|\w+\s+\d{1,2})", text, re.IGNORECASE)
            if date_match:
                due_date = date_match.group(1).strip()
            else:
                due_date = (today + timedelta(days=7)).isoformat()

            # Extract title
            title = text
            title_match = re.search(r"(?:task for|add|create|remind me to)\s+(.+?)(?:\s+due|\s+on|\s+by|\.|\?|$)", text, re.IGNORECASE)
            if title_match:
                title = title_match.group(1).strip().capitalize()
            else:
                title = "Academic Task"

            task_res = create_task(title=title, due_date=due_date, priority="High", session_id=session_id)
            
            # If user also asked for date calculation
            calc_part = ""
            if is_date_calc or "remain" in low or "days" in low:
                steps.append("Calculating deadline...")
                calc = calculate_days_remaining(due_date)
                calc_part = f"\n\n⏱️ **Deadline Analysis**: {calc['human_status']} (Current date: {today.isoformat()})."

            answer = (
                f"✅ **Task Created Successfully**\n\n"
                f"- **Task ID**: #{task_res.get('task_id', 'N/A')}\n"
                f"- **Title**: {task_res.get('title', title)}\n"
                f"- **Due Date**: {task_res.get('due_date', due_date)}\n"
                f"- **Priority**: {task_res.get('priority', 'High')}\n"
                f"- **Status**: Pending"
                f"{calc_part}"
            )
            return {"answer": answer, "steps": steps, "sources": sources}

        # Weekly Report Generation
        if any(w in low for w in ["generate a report", "generate report", "download report", "weekly report", "pdf report"]):
            steps.append("Generating PDF report...")
            rep_res = generate_weekly_report(session_id=session_id)
            if rep_res["success"]:
                answer = (
                    f"📄 **Weekly Administration Report Generated**\n\n"
                    f"Your comprehensive PDF report has been compiled:\n"
                    f"- **Filename**: `{rep_res['filename']}`\n"
                    f"- **Total Tasks**: {rep_res['total_tasks']}\n"
                    f"- **Pending Tasks**: {rep_res['pending_count']}\n"
                    f"- **Completed Tasks**: {rep_res['completed_count']}\n"
                    f"- **Overdue Tasks**: {rep_res['overdue_count']}\n\n"
                    f"You can preview and download the PDF from the **Reports** section in the sidebar."
                )
            else:
                answer = f"Failed to generate report: {rep_res.get('error')}"
            return {"answer": answer, "steps": steps, "sources": sources}

        # Weekly Plan
        if any(w in low for w in ["prepare my plan", "weekly plan", "prepare plan", "upcoming week", "plan for next week"]):
            steps.append("Retrieving database tasks...")
            steps.append("Generating weekly schedule...")
            plan_res = generate_weekly_plan(session_id=session_id)
            
            lines = [f"📅 **Weekly Administration Plan** (Current Date: {today.isoformat()})\n"]
            lines.append(f"- **Active Pending Tasks**: {plan_res['total_pending_tasks']}")
            lines.append(f"- **Overdue Alerts**: {plan_res['overdue_count']}\n")

            if plan_res["overdue_tasks"]:
                lines.append("⚠️ **Immediate Attention (Overdue)**:")
                for o in plan_res["overdue_tasks"]:
                    lines.append(f"- #{o['id']} **{o['title']}** (Due {o['due_date']}, {o['human_status']})")
                lines.append("")

            lines.append("🗓️ **Daily Schedule**:")
            for day_label, tasks in plan_res["schedule"].items():
                if tasks:
                    task_str = ", ".join(f"#{t['id']} {t['title']} [{t['priority']}]" for t in tasks)
                    lines.append(f"- **{day_label}**: {task_str}")
                else:
                    lines.append(f"- **{day_label}**: No tasks scheduled")

            return {"answer": "\n".join(lines), "steps": steps, "sources": sources}

        # Pending or Overdue tasks inspection
        if any(w in low for w in ["how many pending tasks", "pending tasks", "list tasks", "my tasks", "tasks are overdue", "which tasks"]):
            steps.append("Checking pending tasks...")
            is_overdue = True if "overdue" in low else None
            p_res = get_pending_tasks(is_overdue=is_overdue, session_id=session_id)
            tasks = p_res["tasks"]
            if not tasks:
                return {
                    "answer": "You currently have no matching tasks in your database.",
                    "steps": steps,
                    "sources": sources
                }
            lines = [f"📋 **Found {len(tasks)} Task(s)**:\n"]
            for t in tasks:
                badge = "🔴" if t["is_overdue"] else "🟡"
                lines.append(f"{badge} **#{t['id']}: {t['title']}**")
                lines.append(f"   - Due: {t['due_date']} ({t['human_status']})")
                lines.append(f"   - Priority: `{t['priority']}` | Status: `{t['status']}`\n")
            return {"answer": "\n".join(lines), "steps": steps, "sources": sources}

        # Deadline extraction request
        if any(w in low for w in ["extract deadlines", "find all deadlines", "deadlines mentioned"]):
            steps.append("Searching documents...")
            steps.append("Extracting deadlines...")
            d_res = extract_deadlines(query=text, session_id=session_id)
            deadlines = d_res["deadlines"]
            if not deadlines:
                return {
                    "answer": "I scanned your uploaded documents but could not identify any explicit upcoming deadlines.",
                    "steps": steps,
                    "sources": sources
                }
            lines = [f"📌 **Extracted {len(deadlines)} Deadline Candidate(s) for Review**:\n"]
            for d in deadlines:
                lines.append(f"- **{d['event']}**")
                lines.append(f"  - Due Date: `{d['due_date']}` ({d['human_status']})")
                lines.append(f"  - Source: `{d['source_document']}`, Page {d['page_number']}")
                lines.append(f"  - Excerpt: *\"{d['description'][:140]}\"*\n")
            lines.append("Would you like me to permanently add any of these as tasks to your task manager?")
            return {"answer": "\n".join(lines), "steps": steps, "sources": [d["source_document"] for d in deadlines]}

        # Document search & RAG question
        steps.append("Searching documents...")
        rag_res = search_documents(query=text, session_id=session_id)
        if not rag_res["has_results"]:
            conn = get_connection()
            doc_repo = DocumentRepository(conn)
            docs = doc_repo.list_all()
            conn.close()
            available = ", ".join(f"`{d.filename}`" for d in docs[:4]) if docs else "None"
            return {
                "answer": (
                    f"I could not find specific information for **\"{text}\"** in your uploaded documents.\n\n"
                    f"📚 **Indexed documents**: {available}.\n\n"
                    f"Try asking about topics or keywords in these documents (e.g. *\"examination timetable\"*, *\"semester fee circular\"*, or *\"notes\"*)."
                ),
                "steps": steps,
                "sources": []
            }

        chunks = rag_res["chunks"]
        source_names = list(set(c["filename"] for c in chunks))

        # Build clean grounded response
        lines = ["Based on your uploaded documents, here is the verified information:\n"]
        for c in chunks[:3]:
            fn = c["filename"]
            pg = c["page_number"]
            txt = c["text"].strip()
            
            # Clean up spacing
            txt_clean = re.sub(r'[ \t]+', ' ', txt)
            # Break into clean sentences / points
            raw_sents = [s.strip() for s in re.split(r'(?<=[.!?\n])\s+', txt_clean) if len(s.strip()) > 8]
            
            lines.append(f"### 📄 [From {fn}, Page {pg}]:")
            for s in raw_sents[:5]:
                lines.append(f"- {s}")
            lines.append("")

        return {
            "answer": "\n".join(lines),
            "steps": steps,
            "sources": source_names
        }

    def _format_step_name(self, tool_name: str) -> Optional[str]:
        mapping = {
            "tool_search_documents": "Searching documents...",
            "tool_calculate_days_remaining": "Calculating deadline...",
            "tool_create_task": "Creating task in database...",
            "tool_get_pending_tasks": "Checking pending tasks...",
            "tool_update_task_status": "Updating task status...",
            "tool_extract_deadlines": "Extracting deadlines from documents...",
            "tool_generate_weekly_plan": "Generating weekly plan...",
            "tool_generate_weekly_report": "Compiling PDF report..."
        }
        return mapping.get(tool_name, f"Executing {tool_name}...")
