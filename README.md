# LifeOps AI – An Agentic RAG-Based Personal Administration Assistant

**LifeOps AI** is an intermediate-level academic Generative AI project designed to manage fragmented college and administrative information. It combines **Retrieval-Augmented Generation (RAG)**, **LangGraph agent orchestration**, and **mandatory AI tool calling** to help students and professionals organize deadlines, examination schedules, fee circulars, course instructions, and weekly productivity plans.

---

## 🌟 Key Capabilities

1. **Grounded RAG Pipeline**: Semantic vector retrieval powered by **ChromaDB** and the **all-MiniLM-L6-v2** embedding model. Strict anti-hallucination rules ensure the assistant answers only using verified document excerpts with full filename and page number citations.
2. **Agentic Tool Calling**: The AI dynamically selects, validates, and executes tools for database mutations, real-time date math, and report generation.
3. **LangGraph Workflow**: Structured `StateGraph` agent with conditional routing loops for multi-step reasoning (e.g., retrieving a deadline, creating a persistent task, and calculating remaining days in one turn).
4. **Persistent Task Management**: Full SQLite repository layer for tasks, documents, chat history, and an audit log of every tool execution.
5. **Automated Weekly Planning**: Analyzes real database tasks to construct a prioritized 7-day schedule mapped to weekdays.
6. **ReportLab PDF Generation**: Generates downloadable, audit-ready PDF summary reports with clean tabular summaries of active, overdue, and completed items.
7. **Production SaaS Dashboard**: Polished Streamlit interface featuring responsive metric cards, workload distribution meters, upcoming deadline alerts, and document management.
8. **Selectable Color Themes**: Switch between Academic, Ocean, Forest, Dark, and Black & White themes in the Streamlit sidebar or browser app settings.

---

## 🏗️ System Architecture

```
User Request (Streamlit UI / Natural Language)
                    │
                    ▼
       ┌─────────────────────────┐
       │   LangGraph Agent       │
       │  (StateGraph Controller)│
       └────────────┬────────────┘
                    │
       ┌────────────┴────────────┐
       ▼                         ▼
┌──────────────────┐   ┌───────────────────────────┐
│ RAG Pipeline     │   │ Agentic Tools Node        │
│ - PyMuPDF Text   │   │ - search_documents        │
│ - Chunking (650) │   │ - calculate_days_remaining│
│ - ONNX MiniLM    │   │ - create_task             │
│ - ChromaDB Store │   │ - get_pending_tasks       │
└──────────────────┘   │ - update_task_status      │
                       │ - extract_deadlines       │
                       │ - generate_weekly_plan    │
                       │ - generate_weekly_report  │
                       └─────────────┬─────────────┘
                                     │
                       ┌─────────────┴─────────────┐
                       ▼                           ▼
            ┌────────────────────┐      ┌────────────────────┐
            │ SQLite Database    │      │ ReportLab Engine   │
            │ - documents        │      │ - Weekly PDF Report│
            │ - tasks            │      │   with metrics and │
            │ - conversations    │      │   deadlines        │
            │ - tool_logs        │      └────────────────────┘
            └────────────────────┘
```

---

## 🛠️ Technology Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Programming Language** | Python 3.11+ / 3.14 | Core backend and application logic |
| **Frontend Framework** | Streamlit | Modern SaaS productivity dashboard |
| **AI Framework** | LangChain & LangGraph | Agent state management and tool orchestration |
| **LLM Provider Layer** | Google Gemini API (Default) / OpenAI | Provider-agnostic LLM interface with offline fallback |
| **Vector Database** | ChromaDB | Persistent local vector store for document embeddings |
| **Embeddings** | all-MiniLM-L6-v2 | Fast, local ONNX Runtime embedding model |
| **Document Processing** | PyMuPDF, python-docx, openpyxl | PDF, text, Word (`.docx`), and Excel (`.xlsx`) extraction |
| **Database** | SQLite3 | Parameterized, relational persistent storage |
| **Report Generation** | ReportLab | Professional PDF status report compilation |
| **Testing** | Pytest | Automated test suites across all modules |

---

## 📂 Project Structure

```
LifeOps-AI/
│
├── app.py                     # Main Streamlit dashboard application
├── requirements.txt           # Core Python package dependencies
├── README.md                  # Comprehensive documentation and demo guide
├── .env.example               # Template environment configuration
├── .env                       # Local environment variables and secrets
├── .gitignore                 # Untracked artifacts and databases
│
├── backend/
│   ├── __init__.py            # Backend initialization and compatibility shims
│   ├── agent.py               # LifeOpsAgent high-level controller
│   ├── graph.py               # Compiled LangGraph StateGraph workflow
│   ├── rag_pipeline.py        # ChromaDB vector store and semantic search
│   ├── embeddings.py          # Embedding manager (all-MiniLM-L6-v2 via ONNX)
│   ├── document_processor.py  # PyMuPDF extraction, cleaning, and chunking
│   ├── llm_provider.py        # LLM integration layer (Gemini, OpenAI, Offline)
│   └── prompts.py             # System prompts and anti-hallucination templates
│
├── tools/
│   ├── __init__.py            # LangChain tool schemas (ALL_TOOLS)
│   ├── date_tools.py          # calculate_days_remaining and natural date parser
│   ├── task_tools.py          # create_task, get_pending_tasks, update_task_status
│   ├── document_tools.py      # search_documents and extract_deadlines
│   └── report_tools.py        # ReportLab PDF generator (generate_weekly_report)
│
├── database/
│   ├── __init__.py            # Database package
│   ├── db.py                  # SQLite connection and schema migration
│   ├── models.py              # Dataclass entities (Document, Task, Conversation, ToolLog)
│   └── repositories.py        # Parameterized SQLite repository access layer
│
├── ui/
│   ├── __init__.py            # UI package
│   ├── dashboard.py           # Real-time metrics cards, charts, and activity log
│   ├── assistant.py           # Conversational chat with tool execution pills
│   ├── documents.py           # File uploader, status badges, and reindexing
│   ├── tasks.py               # Task CRUD interface, filtering, and priority tags
│   ├── planner.py             # 7-day visual schedule board
│   ├── reports.py             # PDF report generator and download manager
│   ├── settings_page.py       # API key configuration and system diagnostics
│   ├── sample_data.py         # Generator for sample evaluation documents
│   └── styles.py              # Custom SaaS CSS styles
│
├── evaluation/
│   ├── test_questions.json    # Benchmark dataset for evaluation
│   ├── evaluate.py            # Automated evaluation runner
│   └── evaluation_results.json# Measured quantitative results
│
├── tests/
│   ├── __init__.py            # Test package
│   ├── test_database.py       # Unit tests for SQLite models and repositories
│   ├── test_rag.py            # Unit tests for PDF parsing, chunking, and ChromaDB
│   ├── test_tools.py          # Unit tests for all 8 agent tools
│   └── test_agent.py          # Unit tests for LangGraph workflows and RAG
│
├── uploaded_documents/        # Directory for user-uploaded documents
├── reports/                   # Output folder for generated PDF reports
├── data/
│   └── sample_documents/      # Pre-generated sample academic demonstration PDFs
└── chroma_db/                 # Persistent ChromaDB vector storage
```

---

## ⚡ Setup & Installation (Windows PC)

Open **PowerShell** in the project directory:

```powershell
# 1. Open the project folder
cd "C:\Users\deepb\Downloads\Generative AI"

# 2. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 3. Upgrade pip and install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4. Configure your API key (Optional for offline testing, required for live Gemini)
# Copy .env.example to .env and insert your GEMINI_API_KEY
# Get your free key at: https://aistudio.google.com/app/apikey

# 5. Start the Streamlit application
streamlit run app.py
```

The application will launch in your default web browser at `http://localhost:8501`.
If Windows blocks the native `ormsgpack` extension, LifeOps uses the pure-Python MessagePack fallback for LangGraph.

---

## 🎯 8 Registered Agent Tools

1. **`search_documents`**: Queries the ChromaDB vector database using cosine similarity. Returns top-5 relevant chunks with filename and page citations.
2. **`calculate_days_remaining`**: Parses natural and ISO dates (e.g., `"20 November 2026"`, `"tomorrow"`) and calculates the exact remaining days using the real system date.
3. **`create_task`**: Inserts a new task into the SQLite database with validation, priority assignment, and optional document linkage.
4. **`get_pending_tasks`**: Retrieves active pending and in-progress tasks, filtering by priority, overdue status, or upcoming days.
5. **`update_task_status`**: Changes task status (`Pending`, `In Progress`, `Completed`) after verifying the task exists in the database.
6. **`extract_deadlines`**: Scans retrieved document text to identify candidate deadlines for user review before adding them to the task list.
7. **`generate_weekly_plan`**: Analyzes active database tasks to construct a prioritized daily schedule for the upcoming 7 days.
8. **`generate_weekly_report`**: Compiles an executive summary, overdue items, active tasks, and completed achievements into a styled PDF using ReportLab.

---

## 🧪 Automated Testing & Evaluation

### Running Unit Tests

Run the full pytest suite (20 automated tests):

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

### Running Benchmark Evaluation

Run the quantitative evaluation suite:

```powershell
.\.venv\Scripts\python.exe evaluation/evaluate.py
```

### Benchmark Results

| Metric | Target | Measured Score | Status |
| :--- | :--- | :--- | :--- |
| **Retrieval Recall@5** | ≥ 90.0% | **100.0%** (3/3) | ✅ Exceeded |
| **Grounding Faithfulness Rate** | ≥ 95.0% | **100.0%** (1/1) | ✅ Verified (Refused unanswerable question) |
| **Tool Selection Accuracy** | ≥ 90.0% | **100.0%** (3/3) | ✅ 100% Correct Tool Invocations |
| **Workflow Success Rate** | ≥ 90.0% | **100.0%** (7/7) | ✅ Multi-step workflows completed |
| **Error Handling Success** | 100.0% | **100.0%** | ✅ Graceful handling of invalid dates and empty states |

---

## 🎬 Required Project Demonstration Walkthrough

Follow this step-by-step demonstration for your project evaluation:

### Step 1: Open the Application
Run `streamlit run app.py` and navigate to the dashboard.
Use the **Color theme** selector in the sidebar to switch palettes. In the browser interface, choose **Settings → Appearance**; that choice is saved in the browser.

### Step 2: Upload Demonstration Documents
1. In the sidebar, select **📁 My Documents**.
2. Click **"Load 3 Sample Demonstration Documents"** (or upload files from `data/sample_documents/`). Uploads support PDF and text files, Word (`.docx`), and Excel (`.xlsx`) workbooks; each worksheet is indexed separately:
   - `Examination_Timetable.pdf`
   - `College_Fee_Circular.pdf`
   - `Assignment_and_Internship_Notice.pdf`
3. Verify that all 3 documents show the status badge: `🟢 Indexed`.

### Step 3: Ask Document Questions (RAG)
1. Navigate to **💬 AI Assistant**.
2. Click or type: **"What are the important things I need to complete this week?"**
3. Notice the agent executes `Searching documents...` and provides grounded answers with citations (e.g., `[Source: Assignment_and_Internship_Notice.pdf, Page 1]`).

### Step 4: Multi-Step Task Creation & Date Calculation
1. In the chat, ask:
   > *"Create a task for my assignment due on 20 November 2026 and tell me how many days remain."*
2. Observe the agent's multi-step execution:
   - Tool 1: `Creating task in database...`
   - Tool 2: `Calculating deadline...`
3. The agent reports the new Task ID and the exact number of days remaining.

### Step 5: Verify SQLite Persistence
1. Navigate to **📋 My Tasks** in the sidebar.
2. Confirm that the task has been saved in SQLite with its due date, priority, and status.

### Step 6: Generate Weekly Plan
1. Return to the chat or open **📅 Weekly Planner**.
2. Ask the assistant: *"Prepare my weekly plan."*
3. The agent retrieves the active tasks from the database and maps them across the upcoming 7 weekdays.

### Step 7: Generate and Download PDF Report
1. Ask the assistant: *"Generate a report of my completed work."* (or click **"Generate New Weekly Report"** in **📑 Reports**).
2. The agent triggers `Compiling PDF report...` using ReportLab.
3. Open **📑 Reports** and click **⬇️ Download PDF** to preview the compiled document.

---

## 🔒 Security & Grounding Principles

- **Zero Hardcoded Secrets**: All API keys are loaded strictly from the environment or `.env`.
- **Anti-Prompt-Injection**: Retrieved document content is marked as passive reference data, preventing malicious PDFs from overriding system instructions.
- **SQL Injection Prevention**: All SQLite queries use parameterized placeholders (`?`).
- **Strict Grounding**: The agent explicitly states when information is absent rather than hallucinating dates or amounts.

---

## 🔮 Limitations & Future Enhancements

1. **OCR Support**: Currently processes text-based PDFs and text files; adding Tesseract OCR would enable indexing scanned image-only PDFs.
2. **Google Calendar / Outlook Sync**: Expanding tool calling to push verified deadlines to Google Calendar via OAuth2.
3. **Multi-Modal Document Parsing**: Integrating Gemini Flash Vision to parse complex tables, diagrams, and scanned forms.
