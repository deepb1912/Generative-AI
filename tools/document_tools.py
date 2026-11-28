"""Document and deadline extraction tools for LifeOps AI agent."""

import re
import json
from datetime import date
from typing import Dict, Any, List, Optional

from database.db import get_connection
from database.repositories import ToolLogRepository
from backend.rag_pipeline import RAGPipeline
from backend.prompts import format_retrieved_context
from tools.date_tools import parse_date_string, calculate_days_remaining


def search_documents(query: str, document_filter: Optional[str] = None,
                     top_k: int = 5, session_id: str = None,
                     persist_directory: str = None) -> Dict[str, Any]:
    """
    Searches uploaded documents using RAG vector similarity in ChromaDB.
    
    Inputs:
    - query: Search query or question
    - document_filter: Optional specific document filename or ID to restrict search
    - top_k: Number of relevant chunks to retrieve (default 5)
    """
    if not query or not query.strip():
        return {"success": False, "error": "Search query cannot be empty."}

    try:
        rag = RAGPipeline(persist_directory=persist_directory)
        chunks = rag.retrieve(query=query, top_k=top_k, document_filter=document_filter)

        formatted_context = format_retrieved_context(chunks)

        # Log tool execution
        try:
            conn = get_connection()
            log_repo = ToolLogRepository(conn)
            log_repo.log(
                tool_name="search_documents",
                input_summary=f"query='{query}', filter={document_filter}, top_k={top_k}",
                output_summary=f"Found {len(chunks)} chunks",
                status="Success",
                session_id=session_id
            )
            conn.close()
        except Exception:
            pass

        return {
            "success": True,
            "query": query,
            "chunks_found": len(chunks),
            "chunks": chunks,
            "formatted_context": formatted_context,
            "has_results": len(chunks) > 0
        }
    except Exception as e:
        return {"success": False, "error": f"Error searching documents: {str(e)}"}


def extract_deadlines(query: str = "deadlines submission examination due dates fees",
                      document_filter: Optional[str] = None,
                      session_id: str = None,
                      persist_directory: str = None) -> Dict[str, Any]:
    """
    Identifies and extracts deadlines and dates from retrieved document content.
    Returns structured deadline items for user review before task creation.
    """
    search_res = search_documents(
        query=query,
        document_filter=document_filter,
        top_k=6,
        session_id=session_id,
        persist_directory=persist_directory
    )

    if not search_res["success"] or not search_res["has_results"]:
        return {
            "success": True,
            "count": 0,
            "deadlines": [],
            "message": "No relevant document text found to extract deadlines."
        }

    chunks = search_res["chunks"]
    extracted: List[Dict[str, Any]] = []

    # Heuristic and pattern-based extraction
    date_patterns = [
        r"(\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})",
        r"((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4})",
        r"(\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4})",
        r"(\d{4}-\d{2}-\d{2})",
        r"(\d{1,2}/\d{1,2}/\d{4})"
    ]

    seen_keys = set()

    for chunk in chunks:
        text = chunk["text"]
        filename = chunk["filename"]
        page = chunk["page_number"]

        sentences = re.split(r"(?<=[.!?\n])\s+", text)
        for sent in sentences:
            sent_clean = sent.strip()
            if not sent_clean:
                continue

            for pattern in date_patterns:
                matches = re.finditer(pattern, sent_clean, re.IGNORECASE)
                for match in matches:
                    raw_date = match.group(1)
                    try:
                        parsed = parse_date_string(raw_date)
                        key = (parsed.isoformat(), sent_clean[:40])
                        if key in seen_keys:
                            continue
                        seen_keys.add(key)

                        calc = calculate_days_remaining(parsed)
                        
                        # Extract a clean event title from sentence
                        title_candidate = sent_clean[:80]
                        if ":" in title_candidate:
                            title_candidate = title_candidate.split(":")[0].strip()

                        extracted.append({
                            "event": title_candidate,
                            "due_date": parsed.isoformat(),
                            "description": sent_clean,
                            "source_document": filename,
                            "page_number": page,
                            "days_remaining": calc["days_remaining"],
                            "human_status": calc["human_status"],
                            "confidence": "High" if len(raw_date) > 6 else "Medium",
                            "requires_user_confirmation": True
                        })
                    except Exception:
                        continue

    # Log tool execution
    try:
        conn = get_connection()
        log_repo = ToolLogRepository(conn)
        log_repo.log(
            tool_name="extract_deadlines",
            input_summary=f"query='{query}', filter={document_filter}",
            output_summary=f"Extracted {len(extracted)} deadline candidates",
            status="Success",
            session_id=session_id
        )
        conn.close()
    except Exception:
        pass

    return {
        "success": True,
        "count": len(extracted),
        "deadlines": extracted,
        "message": f"Identified {len(extracted)} potential deadlines from '{document_filter or 'documents'}'. Please review before adding to tasks."
    }
