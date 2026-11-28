"""Weekly planner interface for LifeOps AI."""

from datetime import date, timedelta
import streamlit as st

from database.db import get_connection
from database.repositories import TaskRepository
from tools.task_tools import generate_weekly_plan


def render_planner():
    st.markdown("## 📅 Weekly Administration Planner")
    st.markdown("Dynamic schedule generated directly from your active database tasks.")

    conn = get_connection()
    task_repo = TaskRepository(conn)
    metrics = task_repo.get_dashboard_metrics()
    conn.close()

    plan = generate_weekly_plan()
    today = date.today()

    # Summary Row
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Active Pending Tasks</div>
                <div class="metric-value">{plan['total_pending_tasks']}</div>
            </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Due in Next 7 Days</div>
                <div class="metric-value status-progress">{plan['due_this_week_count']}</div>
            </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Overdue Backlog</div>
                <div class="metric-value {'status-overdue' if plan['overdue_count'] > 0 else 'status-complete'}">{plan['overdue_count']}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Overdue alert banner if present
    if plan["overdue_count"] > 0:
        st.error(f"⚠️ **Action Required**: You have {plan['overdue_count']} overdue task(s). Prioritize these before scheduling new work!")
        for ot in plan["overdue_tasks"]:
            st.markdown(f"- 🔴 **#{ot['id']} {ot['title']}** (Due: `{ot['due_date']}`, {ot['human_status']})")
        st.markdown("<br>", unsafe_allow_html=True)

    # 7-Day Visual Planner Schedule
    st.markdown("### 🗓️ Upcoming 7-Day Schedule")
    schedule = plan.get("schedule", {})

    cols = st.columns(len(schedule)) if schedule else []
    for col, (day_label, day_tasks) in zip(cols, schedule.items()):
        with col:
            is_today = today.isoformat() in day_label
            day_class = "planner-day today" if is_today else "planner-day"
            day_name, _, day_date = day_label.partition(" (")
            short_date = date.fromisoformat(day_date.rstrip(")")).strftime("%m/%d")

            st.markdown(f"""
                <div class="{day_class}">
                    <div class="planner-day-header">
                        {day_name[:3]}<br>
                        <span class="planner-day-date">{short_date}</span>
                    </div>
            """, unsafe_allow_html=True)

            if not day_tasks:
                st.markdown('<div class="planner-no-tasks">No tasks</div>', unsafe_allow_html=True)
            else:
                for dt in day_tasks:
                    priority_class = {
                        "Urgent": "urgent",
                        "High": "high",
                        "Medium": "medium",
                        "Low": "low",
                    }.get(dt["priority"], "medium")

                    st.markdown(f"""
                        <div class="planner-task {priority_class}">
                            <b>#{dt['id']}</b> {dt['title'][:30]}
                        </div>
                    """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)
