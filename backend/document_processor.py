"""Document processing pipeline for LifeOps AI.

Extracts text from PDF, text, Word, and Excel files, preserves page numbers,
cleans text, generates SHA-256 hashes for duplicate prevention,
and splits text into semantically coherent overlapping chunks.
"""

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import pymupdf  # PyMuPDF
from docx import Document as WordDocument
from docx.table import Table as WordTable
from openpyxl import load_workbook


SUPPORTED_FILE_EXTENSIONS = (".pdf", ".txt", ".text", ".md", ".csv", ".docx", ".xlsx")


@dataclass
class DocumentChunk:
    chunk_id: str
    document_id: str
    filename: str
    page_number: int
    text: str
    chunk_index: int

    def to_metadata(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "filename": self.filename,
            "page_number": self.page_number,
            "chunk_index": self.chunk_index
        }


def compute_file_hash(file_bytes: bytes) -> str:
    """Computes SHA-256 hash of binary content to prevent duplicate processing."""
    sha256 = hashlib.sha256()
    sha256.update(file_bytes)
    return sha256.hexdigest()


def clean_text(raw_text: str) -> str:
    """Cleans extracted text: normalizes spaces, trims excessive newlines, removes control chars."""
    if not raw_text:
        return ""
    # Normalize unicode spaces
    cleaned = raw_text.replace("\u00a0", " ").replace("\r\n", "\n").replace("\r", "\n")
    # Collapse multiple consecutive newlines (more than 2) to 2
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    # Collapse multiple spaces or tabs
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    return cleaned.strip()


class DocumentProcessor:
    """Extracts text and chunks PDF, text, Word, and Excel documents."""

    def __init__(self, chunk_size: int = 650, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def extract_text_from_file(self, file_path: str) -> List[Tuple[int, str]]:
        """
        Extracts text from PDF, text, Word, or Excel files.
        Word files are represented as one page and each Excel worksheet as one page.
        Returns a list of (page_number, page_text) tuples.
        Page numbers are 1-indexed.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        suffix = path.suffix.lower()
        pages: List[Tuple[int, str]] = []

        if suffix == ".pdf":
            try:
                doc = pymupdf.open(str(path))
                for page_idx in range(len(doc)):
                    page = doc[page_idx]
                    text = clean_text(page.get_text("text"))
                    pages.append((page_idx + 1, text))
                doc.close()
            except Exception as e:
                raise ValueError(f"Failed to extract PDF '{path.name}': {str(e)}")

        elif suffix in [".txt", ".text", ".md", ".csv"]:
            try:
                # Try UTF-8 first, fallback to cp1252
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                except UnicodeDecodeError:
                    with open(path, "r", encoding="cp1252", errors="ignore") as f:
                        content = f.read()
                cleaned = clean_text(content)
                pages.append((1, cleaned))
            except Exception as e:
                raise ValueError(f"Failed to read text file '{path.name}': {str(e)}")

        elif suffix == ".docx":
            try:
                document = WordDocument(str(path))
                content = []
                for item in document.iter_inner_content():
                    if isinstance(item, WordTable):
                        for row in item.rows:
                            cells = [clean_text(cell.text) for cell in row.cells]
                            row_text = " | ".join(cell for cell in cells if cell)
                            if row_text:
                                content.append(row_text)
                    else:
                        paragraph = clean_text(item.text)
                        if paragraph:
                            content.append(paragraph)
                pages.append((1, clean_text("\n".join(content))))
            except Exception as e:
                raise ValueError(f"Failed to extract Word document '{path.name}': {str(e)}")

        elif suffix == ".xlsx":
            try:
                workbook = load_workbook(path, read_only=True, data_only=True)
                try:
                    for sheet_number, worksheet in enumerate(workbook.worksheets, start=1):
                        rows = []
                        for row in worksheet.iter_rows(values_only=True):
                            cells = [str(value).strip() if value is not None else "" for value in row]
                            if any(cells):
                                rows.append(" | ".join(cells))
                        if rows:
                            sheet_text = f"Worksheet: {worksheet.title}\n" + "\n".join(rows)
                            pages.append((sheet_number, clean_text(sheet_text)))
                finally:
                    workbook.close()
            except Exception as e:
                raise ValueError(f"Failed to extract Excel workbook '{path.name}': {str(e)}")

        else:
            allowed = ", ".join(SUPPORTED_FILE_EXTENSIONS)
            raise ValueError(f"Unsupported file format: {suffix}. Allowed: {allowed}")

        # Validate that document contains actual extractable text
        total_chars = sum(len(txt) for _, txt in pages)
        if total_chars == 0:
            raise ValueError(f"Document '{path.name}' contains no extractable text (it may be scanned, image-only, or empty).")

        return pages

    def chunk_document(self, document_id: str, filename: str, pages: List[Tuple[int, str]]) -> List[DocumentChunk]:
        """
        Splits page text into overlapping chunks, preserving page numbers and metadata.
        Uses character/word boundaries with configurable overlap.
        """
        chunks: List[DocumentChunk] = []
        global_chunk_idx = 0

        for page_num, text in pages:
            if not text:
                continue

            # Split page text into chunks
            words = text.split()
            if not words:
                continue

            # Approximate words per chunk based on chunk_size (avg ~5 chars per word)
            words_per_chunk = max(30, self.chunk_size // 5)
            overlap_words = max(5, self.chunk_overlap // 5)
            step = max(10, words_per_chunk - overlap_words)

            for i in range(0, len(words), step):
                chunk_words = words[i:i + words_per_chunk]
                chunk_text = " ".join(chunk_words).strip()
                if not chunk_text:
                    continue

                chunk_id = f"{document_id}_p{page_num}_c{global_chunk_idx}"
                chunks.append(DocumentChunk(
                    chunk_id=chunk_id,
                    document_id=document_id,
                    filename=filename,
                    page_number=page_num,
                    text=chunk_text,
                    chunk_index=global_chunk_idx
                ))
                global_chunk_idx += 1

                # If we've reached the end of words for this page
                if i + words_per_chunk >= len(words):
                    break

        return chunks
