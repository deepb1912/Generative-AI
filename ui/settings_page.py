"""Settings and system diagnostics interface for LifeOps AI."""

import os
import sys
import platform
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv, set_key

from backend.llm_provider import LLMFactory
from database.db import get_connection, init_db, DEFAULT_DB_PATH
from backend.rag_pipeline import RAGPipeline


def render_settings():
    st.markdown("## ⚙️ System Settings & Diagnostics")
    st.markdown("Configure your AI model providers, API credentials, and review storage status.")

    load_dotenv(override=True)
    env_file = Path(".env")

    # Provider & API Configuration
    with st.container():
        st.markdown("### 🤖 Generative AI Provider Configuration")
        
        current_provider = os.getenv("LLM_PROVIDER", "gemini").lower()
        provider_options = ["gemini", "openai"]
        selected_provider = st.selectbox(
            "Selected LLM Provider",
            provider_options,
            index=0 if current_provider == "gemini" else 1
        )

        current_gemini_key = os.getenv("GEMINI_API_KEY", "")
        current_openai_key = os.getenv("OPENAI_API_KEY", "")

        if selected_provider == "gemini":
            st.info("ℹ️ Google Gemini 1.5 Flash provides fast, grounded reasoning with tool calling.")
            api_key = st.text_input(
                "Gemini API Key",
                value=current_gemini_key if current_gemini_key != "your_gemini_api_key_here" else "",
                type="password",
                help="Get your free API key at: https://aistudio.google.com/app/apikey"
            )
            model_name = st.text_input("Gemini Model Name", value=os.getenv("LLM_MODEL", "gemini-1.5-flash"))
        else:
            api_key = st.text_input(
                "OpenAI API Key",
                value=current_openai_key if current_openai_key != "your_openai_api_key_here" else "",
                type="password"
            )
            model_name = st.text_input("OpenAI Model Name", value="gpt-4o-mini")

        col_s1, col_s2 = st.columns([1, 1])
        with col_s1:
            if st.button("💾 Save Credentials to .env", type="primary", use_container_width=True):
                if env_file.exists():
                    set_key(str(env_file), "LLM_PROVIDER", selected_provider)
                    set_key(str(env_file), "LLM_MODEL", model_name)
                    if selected_provider == "gemini":
                        set_key(str(env_file), "GEMINI_API_KEY", api_key)
                    else:
                        set_key(str(env_file), "OPENAI_API_KEY", api_key)
                    os.environ["LLM_PROVIDER"] = selected_provider
                    os.environ["LLM_MODEL"] = model_name
                    if selected_provider == "gemini":
                        os.environ["GEMINI_API_KEY"] = api_key
                    else:
                        os.environ["OPENAI_API_KEY"] = api_key
                    st.success("Configuration updated successfully in `.env`!")
                else:
                    st.error(".env file not found.")

        with col_s2:
            if st.button("🧪 Test API Key Connectivity", use_container_width=True):
                if not api_key:
                    st.warning("Please enter an API key to test.")
                else:
                    with st.spinner("Pinging model provider API..."):
                        try:
                            if selected_provider == "gemini":
                                from langchain_google_genai import ChatGoogleGenerativeAI
                                test_llm = ChatGoogleGenerativeAI(model=model_name, google_api_key=api_key)
                                res = test_llm.invoke("Reply with 'Connected' in 1 word.")
                                st.success(f"Connection Successful! Model response: {res.content.strip()}")
                            else:
                                from langchain_openai import ChatOpenAI
                                test_llm = ChatOpenAI(model=model_name, api_key=api_key)
                                res = test_llm.invoke("Reply with 'Connected' in 1 word.")
                                st.success(f"Connection Successful! Model response: {res.content.strip()}")
                        except Exception as e:
                            st.error(f"Connection Failed: {str(e)}")

    st.markdown("---")

    # Diagnostics Information
    st.markdown("### 🔍 System Diagnostics & Architecture")

    db_path_resolved = Path(DEFAULT_DB_PATH).resolve()
    db_size_kb = round(db_path_resolved.stat().st_size / 1024, 1) if db_path_resolved.exists() else 0

    rag = RAGPipeline()
    chroma_count = rag.count()

    d1, d2 = st.columns(2)
    with d1:
        st.markdown(f"""
            - **Python Runtime**: `{sys.version.split()[0]}`
            - **Platform**: `{platform.system()} {platform.release()}`
            - **SQLite Database Path**: `{db_path_resolved.name}` ({db_size_kb} KB)
            - **Vector Store**: `ChromaDB` (Path: `chroma_db`)
        """)
    with d2:
        st.markdown(f"""
            - **Indexed Vector Chunks**: `{chroma_count}` chunks
            - **Embedding Model**: `all-MiniLM-L6-v2` (ONNX Runtime)
            - **Agent Orchestrator**: `LangGraph` StateGraph
            - **Report Generator**: `ReportLab PDF`
        """)
