"""Task management interface for LifeOps AI."""

from datetime import date, datetime
import streamlit as st

from database.db import get_connection
from database.repositories import TaskRepository, DocumentRepository
from tools.date_tools import calculate_days_remaining


def render_tasks():
    st.markdown("## 📋 Task & Deadline Management")
    st.markdown("Track your academic obligations, exam preparations, assignments, and circular deadlines.")

    conn = get_connection()
    task_repo = TaskRepository(conn)
    doc_repo = DocumentRepository(conn)

    docs = doc_repo.list_all()
    doc_options = {"None": None}
    for d in docs:
        doc_options[f"{d.filename} (ID: {d.id})"] = d.id

    # Create Task Form
    with st.expander("➕ Add New Task Manually", expanded=False):
        with st.form("create_task_form"):
            col_t1, col_t2 = st.columns([2, 1])
            with col_t1:
                title = st.text_input("Task Title *", placeholder="e.g. Submit CS401 GenAI Assignment")
            with col_t2:
                due_date_val = st.date_input("Due Date *", value=date.today())

            col_p1, col_p2 = st.columns([1, 1])
            with col_p1:
                priority = st.selectbox("Priority Level", ["Medium", "High", "Urgent", "Low"])
            with col_p2:
                selected_doc = st.selectbox("Linked Document (Optional)", list(doc_options.keys()))

            description = st.text_area("Description / Instructions (Optional)", placeholder="Enter additional notes or submission requirements...")

            submitted = st.form_submit_button("Save Task to Database", type="primary")
            if submitted:
                if not title.strip():
                    st.error("Task title cannot be empty.")
                else:
                    task = task_repo.create(
                        title=title.strip(),
                        due_date=due_date_val,
                        description=description.strip(),
                        priority=priority,
                        status="Pending",
                        source_document_id=doc_options[selected_doc]
                    )
                    st.success(f"✅ Task #{task.id} '{task.title}' saved successfully!")
                    st.rerun()

    st.markdown("---")

    # Filters Row
    f_col1, f_col2, f_col3 = st.columns([2, 2, 2])
    with f_col1:
        status_filter = st.selectbox("Filter Status", ["All", "Pending", "In Progress", "Completed"])
    with f_col2:
        priority_filter = st.selectbox("Filter Priority", ["All", "Urgent", "High", "Medium", "Low"])
    with f_col3:
        only_overdue = st.checkbox("Show Overdue Only", value=False)

    # Fetch tasks matching filter
    status_arg = None if status_filter == "All" else status_filter
    priority_arg = None if priority_filter == "All" else priority_filter
    overdue_arg = True if only_overdue else None

    tasks = task_repo.list_tasks(status=status_arg, priority=priority_arg, is_overdue=overdue_arg)

    if not tasks:
        st.info("No tasks found matching your filters. Add a task above or create one via the AI Assistant.")
        conn.close()
        return

    st.markdown(f"**Showing {len(tasks)} Task(s)**")

    for task in tasks:
        calc = calculate_days_remaining(task.due_date)
        is_overdue = calc["is_overdue"]

        with st.container():
            col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 1.5])

            with col1:
                st.markdown(f"**#{task.id} {task.title}**")
                if task.description:
                    st.caption(task.description)
                if task.source_document_name:
                    st.caption(f"Linked Doc: 📄 *{task.source_document_name}*")

            with col2:
                status_color = "badge-overdue" if is_overdue else "badge-pending"
                st.markdown(f"📅 `{task.due_date}`")
                st.markdown(f"<span class='{status_color}'>{calc['human_status']}</span>", unsafe_allow_html=True)

            with col3:
                pri_colors = {
                    "Urgent": "red",
                    "High": "orange",
                    "Medium": "blue",
                    "Low": "gray"
                }
                st.markdown(f":{pri_colors.get(task.priority, 'gray')}[**{task.priority}** Priority]")

            with col4:
                # Status updater
                new_stat = st.selectbox(
                    "Status",
                    ["Pending", "In Progress", "Completed"],
                    index=["Pending", "In Progress", "Completed"].index(task.status),
                    key=f"status_sel_{task.id}",
                    label_visibility="collapsed"
                )
                if new_stat != task.status:
                    task_repo.update_status(task.id, new_stat)
                    st.rerun()

            with col5:
                if st.button("🗑️ Delete", key=f"del_task_{task.id}", type="secondary"):
                    task_repo.delete(task.id)
                    st.success(f"Task #{task.id} deleted.")
                    st.rerun()

            st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px solid #e5e7eb;'>", unsafe_allow_html=True)

    conn.close()
