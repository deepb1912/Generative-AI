"""Automated tests for Document Processing and RAG Pipeline."""

import os
import shutil
import tempfile
import pytest
from pathlib import Path
import pymupdf
from docx import Document as WordDocument
from openpyxl import Workbook

from backend.document_processor import (
    DocumentProcessor,
    compute_file_hash,
    clean_text,
    DocumentChunk
)
from backend.rag_pipeline import RAGPipeline
from backend.prompts import format_retrieved_context


@pytest.fixture
def temp_dir():
    d = tempfile.mkdtemp()
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def sample_pdf(temp_dir):
    """Creates a realistic 2-page sample PDF for testing."""
    pdf_path = os.path.join(temp_dir, "academic_calendar.pdf")
    doc = pymupdf.open()

    # Page 1
    page1 = doc.new_page()
    page1.insert_text(
        (50, 50),
        "Department of Computer Science - Academic Notice\n\n"
        "1. Mid-Term Examination starts on 15 December 2026.\n"
        "2. Database Systems assignment submission deadline is 20 November 2026.\n"
        "3. Late submissions will incur a 10% penalty per day.",
        fontsize=11
    )

    # Page 2
    page2 = doc.new_page()
    page2.insert_text(
        (50, 50),
        "Semester Fee Schedule & Regulations\n\n"
        "4. Tuition fee of $3,500 must be cleared by 30 November 2026.\n"
        "5. Internship report presentations will take place on 10 January 2027.",
        fontsize=11
    )

    doc.save(pdf_path)
    doc.close()
    return pdf_path


@pytest.fixture
def sample_txt(temp_dir):
    """Creates a sample text notice."""
    txt_path = os.path.join(temp_dir, "hackathon_notice.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(
            "Annual College Hackathon 2026\n"
            "Registration deadline: 25 November 2026.\n"
            "Team size: 3-4 students.\n"
            "Cash prize for the winning project: $1,000."
        )
    return txt_path


@pytest.fixture
def sample_docx(temp_dir):
    """Creates a Word document with both paragraph and table content."""
    docx_path = os.path.join(temp_dir, "academic_notice.docx")
    document = WordDocument()
    document.add_paragraph("Academic Notice")
    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Submission deadline"
    table.rows[0].cells[1].text = "25 November 2026"
    document.save(docx_path)
    return docx_path


@pytest.fixture
def sample_xlsx(temp_dir):
    """Creates a workbook with content on multiple worksheets."""
    xlsx_path = os.path.join(temp_dir, "academic_schedule.xlsx")
    workbook = Workbook()
    deadlines = workbook.active
    deadlines.title = "Deadlines"
    deadlines.append(["Assignment", "Due date"])
    deadlines.append(["Database Systems", "20 November 2026"])
    exams = workbook.create_sheet("Exams")
    exams.append(["Course", "Exam date"])
    exams.append(["Networks", "15 December 2026"])
    workbook.save(xlsx_path)
    return xlsx_path


def test_compute_file_hash_and_clean_text():
    data = b"Sample document bytes"
    h1 = compute_file_hash(data)
    h2 = compute_file_hash(data)
    assert h1 == h2
    assert len(h1) == 64

    # Test clean text
    raw = "  Hello \t\t world! \n\n\n\n Extra newlines. \r\n Windows line break.  "
    cleaned = clean_text(raw)
    assert "\t" not in cleaned
    assert "\n\n\n" not in cleaned
    assert "Hello world!" in cleaned


def test_pdf_extraction_page_preservation(sample_pdf):
    processor = DocumentProcessor(chunk_size=300, chunk_overlap=50)
    pages = processor.extract_text_from_file(sample_pdf)

    assert len(pages) == 2
    assert pages[0][0] == 1
    assert "Database Systems assignment" in pages[0][1]
    assert pages[1][0] == 2
    assert "Tuition fee" in pages[1][1]


def test_txt_extraction(sample_txt):
    processor = DocumentProcessor()
    pages = processor.extract_text_from_file(sample_txt)

    assert len(pages) == 1
    assert pages[0][0] == 1
    assert "Annual College Hackathon" in pages[0][1]


def test_docx_extraction_includes_paragraphs_and_tables(sample_docx):
    pages = DocumentProcessor().extract_text_from_file(sample_docx)

    assert len(pages) == 1
    assert pages[0][0] == 1
    assert "Academic Notice" in pages[0][1]
    assert "Submission deadline | 25 November 2026" in pages[0][1]


def test_xlsx_extraction_preserves_worksheet_names_and_pages(sample_xlsx):
    pages = DocumentProcessor().extract_text_from_file(sample_xlsx)

    assert len(pages) == 2
    assert pages[0][0] == 1
    assert "Worksheet: Deadlines" in pages[0][1]
    assert "Database Systems" in pages[0][1]
    assert pages[1][0] == 2
    assert "Worksheet: Exams" in pages[1][1]
    assert "Networks" in pages[1][1]


def test_empty_pdf_detection(temp_dir):
    empty_pdf = os.path.join(temp_dir, "empty.pdf")
    doc = pymupdf.open()
    doc.new_page()  # Blank page
    doc.save(empty_pdf)
    doc.close()

    processor = DocumentProcessor()
    with pytest.raises(ValueError, match="contains no extractable text"):
        processor.extract_text_from_file(empty_pdf)


def test_unsupported_file_extension(temp_dir):
    invalid_file = os.path.join(temp_dir, "image.png")
    with open(invalid_file, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")

    processor = DocumentProcessor()
    with pytest.raises(ValueError, match="Unsupported file format"):
        processor.extract_text_from_file(invalid_file)


def test_document_chunking(sample_pdf):
    processor = DocumentProcessor(chunk_size=200, chunk_overlap=30)
    pages = processor.extract_text_from_file(sample_pdf)
    chunks = processor.chunk_document("doc_test_1", "academic_calendar.pdf", pages)

    assert len(chunks) >= 2
    # Verify metadata preservation
    assert chunks[0].document_id == "doc_test_1"
    assert chunks[0].filename == "academic_calendar.pdf"
    assert chunks[0].page_number in [1, 2]
    assert chunks[0].chunk_id.startswith("doc_test_1_p")


def test_rag_chromadb_index_and_retrieval(temp_dir, sample_pdf):
    chroma_dir = os.path.join(temp_dir, "test_chroma")
    rag = RAGPipeline(persist_directory=chroma_dir)

    processor = DocumentProcessor(chunk_size=300, chunk_overlap=50)
    pages = processor.extract_text_from_file(sample_pdf)
    chunks = processor.chunk_document("doc_cal_1", "academic_calendar.pdf", pages)

    # Index chunks
    indexed_count = rag.index_document_chunks(chunks)
    assert indexed_count == len(chunks)
    assert rag.count() == len(chunks)

    # Retrieve relevant query: Database assignment
    results = rag.retrieve("When is the database assignment deadline?", top_k=2)
    assert len(results) > 0
    top_hit = results[0]
    assert "academic_calendar.pdf" == top_hit["filename"]
    assert "assignment" in top_hit["text"].lower()

    # Formatted context check
    context_str = format_retrieved_context(results)
    assert "Source 1: academic_calendar.pdf" in context_str

    # Delete document
    rag.delete_document("doc_cal_1")
    assert rag.count() == 0


def test_rag_filename_filter_supports_office_documents(temp_dir):
    rag = RAGPipeline(persist_directory=os.path.join(temp_dir, "office_filter_chroma"))
    chunks = [
        DocumentChunk(
            chunk_id="doc_schedule_p1_c0",
            document_id="doc_schedule",
            filename="schedule.xlsx",
            page_number=1,
            text="Database Systems assignment submission deadline is 20 November 2026.",
            chunk_index=0,
        ),
        DocumentChunk(
            chunk_id="doc_notice_p1_c0",
            document_id="doc_notice",
            filename="notice.docx",
            page_number=1,
            text="Database Systems assignment submission deadline is 20 November 2026.",
            chunk_index=0,
        ),
    ]
    rag.index_document_chunks(chunks)

    results = rag.retrieve(
        "Database Systems assignment submission deadline",
        top_k=2,
        document_filter="schedule.xlsx",
    )

    assert results
    assert all(result["filename"] == "schedule.xlsx" for result in results)
