"""Document management interface for LifeOps AI."""

import os
import uuid
from pathlib import Path
import streamlit as st

from database.db import get_connection
from database.repositories import DocumentRepository
from backend.document_processor import (
    DocumentProcessor,
    SUPPORTED_FILE_EXTENSIONS,
    compute_file_hash,
)
from backend.rag_pipeline import RAGPipeline

UPLOAD_DIR = os.getenv("UPLOAD_DIRECTORY", "uploaded_documents")


def process_and_index_file(file_name: str, file_bytes: bytes, doc_repo: DocumentRepository, rag: RAGPipeline):
    """Saves file to disk, computes hash, checks duplicates, chunks text, and indexes in ChromaDB."""
    Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file_name)

    # 1. Compute content hash
    content_hash = compute_file_hash(file_bytes)

    # 2. Check duplicate
    existing = doc_repo.get_by_hash(content_hash)
    if existing:
        st.warning(f"⚠️ Document '{file_name}' has already been uploaded previously (ID: {existing.id}, Status: {existing.processing_status}). Skipping duplicate.")
        return False

    # 3. Save physical file
    with open(file_path, "wb") as f:
        f.write(file_bytes)

    doc_id = f"doc_{uuid.uuid4().hex[:12]}"
    doc = doc_repo.create(
        doc_id=doc_id,
        filename=file_name,
        file_path=file_path,
        content_hash=content_hash,
        status="Processing"
    )

    try:
        # 4. Extract text page by page
        processor = DocumentProcessor()
        pages = processor.extract_text_from_file(file_path)

        # 5. Chunk text with page preservation
        chunks = processor.chunk_document(doc_id=doc_id, filename=file_name, pages=pages)

        # 6. Index into ChromaDB
        indexed_count = rag.index_document_chunks(chunks)

        # 7. Update status to Indexed
        doc_repo.update_status(
            doc_id=doc_id,
            status="Indexed",
            page_count=len(pages),
            chunk_count=indexed_count
        )
        st.success(f"✅ '{file_name}' successfully processed and indexed ({len(pages)} page(s), {indexed_count} chunk(s)).")
        return True
    except Exception as e:
        error_msg = str(e)
        doc_repo.update_status(doc_id=doc_id, status="Failed", error_message=error_msg)
        st.error(f"❌ Failed to process '{file_name}': {error_msg}")
        return False


def render_documents():
    st.markdown("## 📁 Document Management")
    st.markdown("Upload college notices, examination timetables, fee circulars, and notes for RAG indexing.")

    conn = get_connection()
    doc_repo = DocumentRepository(conn)
    rag = RAGPipeline()

    # Document Upload Section
    with st.expander("📤 Upload New Documents (PDF, text, Word, Excel)", expanded=True):
        uploaded_files = st.file_uploader(
            "Select one or more supported documents",
            type=[extension[1:] for extension in SUPPORTED_FILE_EXTENSIONS],
            accept_multiple_files=True
        )

        col_up1, col_up2 = st.columns([1, 1])
        with col_up1:
            if st.button("Process & Index Uploads", type="primary", use_container_width=True):
                if not uploaded_files:
                    st.warning("Please select at least one file before clicking upload.")
                else:
                    for f in uploaded_files:
                        with st.spinner(f"Processing and embedding '{f.name}'..."):
                            process_and_index_file(f.name, f.getvalue(), doc_repo, rag)
                    st.rerun()

        with col_up2:
            if st.button("Load 3 Sample Demonstration Documents", use_container_width=True):
                with st.spinner("Generating and indexing 3 sample academic notices..."):
                    from ui.sample_data import generate_sample_documents
                    created_files = generate_sample_documents()
                    for name, bytes_data in created_files.items():
                        process_and_index_file(name, bytes_data, doc_repo, rag)
                st.rerun()

    st.markdown("---")

    # Document List Section
    st.markdown("### 📚 Indexed Knowledge Base")
    documents = doc_repo.list_all()

    if not documents:
        st.info("No documents uploaded yet. Upload a document above or click 'Load 3 Sample Demonstration Documents'.")
        conn.close()
        return

    for doc in documents:
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 2])

            with col1:
                st.markdown(f"📄 **{doc.filename}**")
                st.caption(f"ID: `{doc.id}` | Pages: {doc.page_count} | Chunks: {doc.chunk_count}")

            with col2:
                st.caption(f"Uploaded: {doc.uploaded_at[:10]}")

            with col3:
                status_color = {
                    "Indexed": "green",
                    "Uploaded": "blue",
                    "Processing": "orange",
                    "Failed": "red"
                }.get(doc.processing_status, "gray")
                st.markdown(f":{status_color}[**{doc.processing_status}**]")
                if doc.error_message:
                    st.caption(f"Error: {doc.error_message[:40]}...")

            with col4:
                if st.button("🔄 Reprocess", key=f"reproc_{doc.id}"):
                    with st.spinner(f"Reprocessing {doc.filename}..."):
                        rag.delete_document(doc.id)
                        if os.path.exists(doc.file_path):
                            with open(doc.file_path, "rb") as f:
                                data = f.read()
                            processor = DocumentProcessor()
                            try:
                                pages = processor.extract_text_from_file(doc.file_path)
                                chunks = processor.chunk_document(doc.id, doc.filename, pages)
                                rag.index_document_chunks(chunks)
                                doc_repo.update_status(doc.id, "Indexed", len(pages), len(chunks), None)
                                st.success("Reprocessed successfully!")
                            except Exception as e:
                                doc_repo.update_status(doc.id, "Failed", error_message=str(e))
                                st.error(f"Reprocessing failed: {e}")
                        st.rerun()

            with col5:
                if st.button("🗑️ Delete", key=f"del_{doc.id}", type="secondary"):
                    # Delete from ChromaDB
                    rag.delete_document(doc.id)
                    # Delete physical file
                    if os.path.exists(doc.file_path):
                        try:
                            os.remove(doc.file_path)
                        except Exception:
                            pass
                    # Delete from SQLite
                    doc_repo.delete(doc.id)
                    st.success(f"Deleted '{doc.filename}'.")
                    st.rerun()

            st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px solid #f0f0f0;'>", unsafe_allow_html=True)

    conn.close()
