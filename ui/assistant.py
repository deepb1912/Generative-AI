"""AI Chat Assistant interface for LifeOps AI."""

import uuid
import streamlit as st
from backend.agent import LifeOpsAgent
from database.db import get_connection
from database.repositories import ConversationRepository


def render_assistant():
    st.markdown("## 💬 LifeOps AI Assistant")
    st.markdown("Ask questions grounded in your uploaded documents, schedule tasks, extract deadlines, and query deadlines.")

    # Initialize session ID in Streamlit session state
    if "session_id" not in st.session_state:
        st.session_state.session_id = f"sess_{uuid.uuid4().hex[:8]}"

    if "chat_history" not in st.session_state:
        # Load from SQLite
        conn = get_connection()
        conv_repo = ConversationRepository(conn)
        db_history = conv_repo.get_history(st.session_state.session_id, limit=30)
        conn.close()

        st.session_state.chat_history = []
        for h in db_history:
            st.session_state.chat_history.append({"role": "user", "content": h.user_message})
            st.session_state.chat_history.append({"role": "assistant", "content": h.assistant_message})

    # Header Controls Row
    col_hdr1, col_hdr2 = st.columns([4, 1])
    with col_hdr2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            conn = get_connection()
            conv_repo = ConversationRepository(conn)
            conv_repo.clear_session(st.session_state.session_id)
            conn.close()
            st.session_state.chat_history = []
            st.rerun()

    # Quick Suggestion Chips for demonstration
    st.markdown("**Quick Demonstration Prompts:**")
    prompts_col1, prompts_col2 = st.columns(2)
    with prompts_col1:
        if st.button("📖 What are the important things I need to complete this week?", use_container_width=True):
            st.session_state.pending_prompt = "What are the important things I need to complete this week?"
        if st.button("➕ Create task for assignment due on 20 November & check days remaining", use_container_width=True):
            st.session_state.pending_prompt = "Create a task for my assignment due on 20 November and tell me how many days remain."
        if st.button("📅 Prepare my weekly plan", use_container_width=True):
            st.session_state.pending_prompt = "Prepare my weekly plan."
    with prompts_col2:
        if st.button("📄 Generate a report of my completed work", use_container_width=True):
            st.session_state.pending_prompt = "Generate a report of my completed work."
        if st.button("🔍 Find all deadlines mentioned in my documents", use_container_width=True):
            st.session_state.pending_prompt = "Find all deadlines mentioned in my documents."
        if st.button("💰 What is the semester fee mentioned in my college circular?", use_container_width=True):
            st.session_state.pending_prompt = "What is the fee mentioned in my college circular?"

    st.markdown("---")

    # Render Chat History
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            if "steps" in msg and msg["steps"]:
                steps_html = "".join([f"<span class='tool-pill'>⚙️ {s}</span>" for s in msg["steps"]])
                st.markdown(steps_html, unsafe_allow_html=True)
            st.markdown(msg["content"])
            if "sources" in msg and msg["sources"]:
                with st.expander("📚 Verified Document Sources"):
                    for src in msg["sources"]:
                        st.markdown(f"- 📄 `{src}`")

    # Input handling
    user_input = st.chat_input("Ask a question, create a task, or extract deadlines...")
    if "pending_prompt" in st.session_state and st.session_state.pending_prompt:
        user_input = st.session_state.pending_prompt
        st.session_state.pending_prompt = None

    if user_input:
        # Append User Message
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Agent Processing
        agent = LifeOpsAgent()
        with st.chat_message("assistant"):
            with st.spinner("LifeOps Agent thinking & checking knowledge base..."):
                response = agent.chat(user_input, session_id=st.session_state.session_id)

            steps = response.get("steps", [])
            if steps:
                steps_html = "".join([f"<span class='tool-pill'>⚙️ {s}</span>" for s in steps])
                st.markdown(steps_html, unsafe_allow_html=True)

            answer = response.get("answer", "")
            st.markdown(answer)

            sources = response.get("sources", [])
            if sources:
                with st.expander("📚 Verified Document Sources"):
                    for src in sources:
                        st.markdown(f"- 📄 `{src}`")

            # Save assistant response to session state
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer,
                "steps": steps,
                "sources": sources
            })
