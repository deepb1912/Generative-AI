"""LifeOps AI - An Agentic RAG-Based Personal Administration Assistant.

Main application entry point orchestrating sidebar navigation, theme styling,
and module rendering.
"""

import sys
import os
from datetime import date
import streamlit as st
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()

# Set up Streamlit page configuration
st.set_page_config(
    page_title="LifeOps AI – Personal Administration Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

from ui.styles import THEMES, apply_custom_styles

# Initialize database schema on startup.
from database.db import init_db
init_db()

# Apply the selected color theme before rendering the rest of the interface.
st.session_state.setdefault("app_theme", "Academic")
apply_custom_styles(st.session_state["app_theme"])

# Import UI screens
from ui.dashboard import render_dashboard
from ui.documents import render_documents
from ui.tasks import render_tasks
from ui.planner import render_planner
from ui.reports import render_reports
from ui.settings_page import render_settings
from backend.llm_provider import LLMFactory

# Sidebar Navigation
with st.sidebar:
    st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
            <span style="font-size: 2rem;">🎓</span>
            <div>
                <div style="font-size: 1.25rem; font-weight: 800; color: var(--lifeops-accent); line-height: 1.1;">LifeOps AI</div>
                <div style="font-size: 0.72rem; color: var(--lifeops-muted); font-weight: 500;">Agentic Administration Assistant</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    nav_selection = st.radio(
        "Navigation",
        [
            "📊 Dashboard",
            "💬 AI Assistant",
            "📁 My Documents",
            "📋 My Tasks",
            "📅 Weekly Planner",
            "📑 Reports",
            "⚙️ Settings"
        ],
        label_visibility="collapsed"
    )

    st.selectbox(
        "Color theme",
        options=list(THEMES),
        key="app_theme",
        help="Choose a color palette for the application.",
    )

    st.markdown("---")

    # Status Indicators in Sidebar
    today_str = date.today().strftime("%B %d, %Y")
    st.caption(f"📅 **Current Date**: {today_str}")

    is_configured = LLMFactory.is_configured()
    status_label = "🟢 API Key Active" if is_configured else "🟡 Offline / Demo Mode"
    provider_name = os.getenv("LLM_PROVIDER", "gemini").capitalize()
    st.caption(f"🧠 **AI Engine**: {provider_name} ({status_label})")

    st.markdown("""
        <div style="font-size: 0.7rem; color: var(--lifeops-muted); margin-top: 24px; text-align: center;">
            LifeOps AI v1.0 • Generative AI & RAG<br>LangGraph • ChromaDB • SQLite
        </div>
    """, unsafe_allow_html=True)

# Main Navigation Router
if nav_selection == "📊 Dashboard":
    render_dashboard()
elif nav_selection == "💬 AI Assistant":
    from ui.assistant import render_assistant

    render_assistant()
elif nav_selection == "📁 My Documents":
    render_documents()
elif nav_selection == "📋 My Tasks":
    render_tasks()
elif nav_selection == "📅 Weekly Planner":
    render_planner()
elif nav_selection == "📑 Reports":
    render_reports()
elif nav_selection == "⚙️ Settings":
    render_settings()
