"""Dashboard screen for LifeOps AI."""

from textwrap import dedent

import streamlit as st
from datetime import date

from database.db import get_connection
from database.repositories import TaskRepository, ToolLogRepository


def _build_task_distribution_html(metrics: dict) -> str:
    statuses = [
        ("Pending", int(metrics["pending_tasks"]), "pending"),
        ("In progress", int(metrics["in_progress_tasks"]), "progress"),
        ("Completed", int(metrics["completed_tasks"]), "complete"),
    ]
    total = sum(count for _, count, _ in statuses)
    overdue = int(metrics["overdue_tasks"])

    if total == 0:
        return (
            '<div class="distribution-empty">'
            "No tasks yet. Use the AI Assistant or Tasks page to add tasks."
            "</div>"
        )

    status_rows = "".join(
        f'<div class="distribution-row">'
        f'<div class="distribution-row-heading">'
        f'<span class="distribution-label"><span class="distribution-dot distribution-{key}"></span>'
        f'{label}</span>'
        f'<span class="distribution-row-value"><strong>{count}</strong>'
        f'<span>{count / total:.0%}</span></span>'
        f"</div>"
        f'<div class="distribution-track" role="img" aria-label="{label}: {count} tasks, {count / total:.0%}">'
        f'<div class="distribution-segment distribution-{key}" '
        f'style="width:{count / total * 100:.2f}%"></div>'
        f"</div>"
        f"</div>"
        for label, count, key in statuses
    )
    overdue_class = "distribution-overdue active" if overdue else "distribution-overdue"
    if overdue == 1:
        overdue_text = "1 overdue task needs attention"
    elif overdue:
        overdue_text = f"{overdue} overdue tasks need attention"
    else:
        overdue_text = "No overdue tasks"

    return dedent(f"""
        <div class="distribution-card">
            <div class="distribution-header">
                <div><strong>{total}</strong><span> tasks tracked</span></div>
                <span>By status</span>
            </div>
            <div class="distribution-rows">{status_rows}</div>
            <div class="{overdue_class}">{overdue_text}</div>
        </div>
    """).strip()


def render_dashboard():
    st.markdown("## 📊 Personal Administration Dashboard")
    st.markdown("Real-time overview of your academic schedules, active tasks, and indexed documents.")

    conn = get_connection()
    try:
        task_repo = TaskRepository(conn)
        log_repo = ToolLogRepository(conn)

        metrics = task_repo.get_dashboard_metrics()
        recent_logs = log_repo.get_recent(limit=6)
    finally:
        conn.close()

    # Top Row: Key Performance Metrics Cards
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Documents</div>
                <div class="metric-value">{metrics['total_documents']}</div>
                <div class="metric-subtext">{metrics['indexed_documents']} Indexed</div>
            </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Total Tasks</div>
                <div class="metric-value">{metrics['total_tasks']}</div>
                <div class="metric-subtext">All Recorded</div>
            </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Pending</div>
                <div class="metric-value status-pending">{metrics['pending_tasks']}</div>
                <div class="metric-subtext">Awaiting Action</div>
            </div>
        """, unsafe_allow_html=True)

    c4, c5, c6 = st.columns(3)

    with c4:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">In Progress</div>
                <div class="metric-value status-progress">{metrics['in_progress_tasks']}</div>
                <div class="metric-subtext">Underway</div>
            </div>
        """, unsafe_allow_html=True)

    with c5:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Completed</div>
                <div class="metric-value status-complete">{metrics['completed_tasks']}</div>
                <div class="metric-subtext">Done & Archived</div>
            </div>
        """, unsafe_allow_html=True)

    with c6:
        overdue_class = "status-overdue" if metrics["overdue_tasks"] else ""
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Overdue</div>
                <div class="metric-value {overdue_class}">{metrics['overdue_tasks']}</div>
                <div class="metric-subtext">Requires Attention</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Middle Row: Charts & Upcoming Deadlines
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown("### 🗓️ Upcoming Deadlines")
        upcoming = metrics.get("upcoming_deadlines", [])

        if not upcoming:
            st.info("🎉 No upcoming deadlines pending! You're completely up to date.")
        else:
            for t in upcoming:
                today_str = date.today().isoformat()
                is_overdue = t["due_date"] < today_str
                badge_class = "badge-overdue" if is_overdue else "badge-pending"
                status_text = "OVERDUE" if is_overdue else f"Due: {t['due_date']}"

                st.markdown(f"""
                    <div class="dashboard-deadline">
                        <div>
                            <div class="dashboard-deadline-title">{t['title']}</div>
                            <div class="dashboard-deadline-meta">Priority: <b>{t['priority']}</b> {f'| Source: {t.get("source_document_name")}' if t.get("source_document_name") else ''}</div>
                        </div>
                        <span class="{badge_class}">{status_text}</span>
                    </div>
                """, unsafe_allow_html=True)

    with col_right:
        st.markdown("### 📈 Task Distribution")
        st.markdown(_build_task_distribution_html(metrics), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Bottom Row: Recent Agent Activity Audit Log
    st.markdown("### ⚡ Recent Agent Activity & Tool Execution")
    if not recent_logs:
        st.markdown("*No AI tool invocations recorded yet. Ask the AI assistant a question or create tasks to see live activity.*")
    else:
        for l in recent_logs:
            time_str = l.created_at[:19].replace("T", " ") if l.created_at else "Just now"
            status_icon = "✅" if l.status == "Success" else "❌"
            st.markdown(f"""
                <div class="dashboard-activity">
                    <div>
                        <span class="dashboard-activity-name">{status_icon} {l.tool_name}</span>
                        <span class="dashboard-activity-summary" style="margin-left: 8px;">{l.input_summary[:65]}</span>
                    </div>
                    <div class="dashboard-activity-time">{time_str}</div>
                </div>
            """, unsafe_allow_html=True)
