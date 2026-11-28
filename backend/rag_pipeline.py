"""RAG Pipeline and ChromaDB Vector Store integration for LifeOps AI.

Manages vector embeddings, indexing of document chunks, semantic retrieval,
and context assembly with strict source attribution.
"""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

from backend.embeddings import get_default_embedding_function
from backend.document_processor import DocumentChunk, SUPPORTED_FILE_EXTENSIONS
import chromadb
from chromadb.config import Settings

load_dotenv()

DEFAULT_CHROMA_DIR = os.getenv("CHROMA_PERSIST_DIRECTORY", "chroma_db")
COLLECTION_NAME = "lifeops_documents"


class RAGPipeline:
    """Manages document vector storage and semantic retrieval using ChromaDB."""

    def __init__(self, persist_directory: Optional[str] = None):
        self.persist_directory = persist_directory or DEFAULT_CHROMA_DIR
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=str(Path(self.persist_directory).resolve()),
            settings=Settings(anonymized_telemetry=False)
        )
        self.embedding_fn = get_default_embedding_function()
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )

    def index_document_chunks(self, chunks: List[DocumentChunk]) -> int:
        """
        Indexes a list of DocumentChunks into ChromaDB.
        Returns the number of successfully indexed chunks.
        """
        if not chunks:
            return 0

        ids = [c.chunk_id for c in chunks]
        documents = [c.text for c in chunks]
        metadatas = [c.to_metadata() for c in chunks]

        # ChromaDB batch add (batches of 100 for safety)
        batch_size = 100
        for i in range(0, len(ids), batch_size):
            self.collection.upsert(
                ids=ids[i:i + batch_size],
                documents=documents[i:i + batch_size],
                metadatas=metadatas[i:i + batch_size]
            )

        return len(chunks)

    def retrieve(self, query: str, top_k: int = 5, document_filter: Optional[str] = None,
                 min_similarity: float = 0.15) -> List[Dict[str, Any]]:
        """
        Retrieves top_k most semantically relevant chunks for a query.
        Filters out low-confidence/irrelevant chunks where cosine similarity < min_similarity.
        Supports document-specific filtering (by document_id or filename) and hybrid filename matching.
        """
        import re
        query = query.strip()
        if not query:
            return []

        # Check if collection is empty
        count = self.collection.count()
        if count == 0:
            return []

        actual_k = min(top_k, count)
        where_filter = None
        if document_filter:
            # If document_filter looks like an ID or filename
            if Path(document_filter).suffix.lower() in SUPPORTED_FILE_EXTENSIONS:
                where_filter = {"filename": document_filter}
            else:
                where_filter = {"document_id": document_filter}

        query_args = {
            "query_texts": [query],
            "n_results": actual_k
        }
        if where_filter:
            query_args["where"] = where_filter

        results = self.collection.query(**query_args)

        retrieved_items = []
        seen_chunk_ids = set()
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            metas = results["metadatas"][0] if "metadatas" in results else [{}] * len(docs)
            distances = results["distances"][0] if "distances" in results else [0.0] * len(docs)

            for doc_text, meta, dist in zip(docs, metas, distances):
                # Cosine distance: smaller is closer, similarity ~ 1 - distance
                similarity = round(max(0.0, 1.0 - float(dist)), 4) if dist is not None else 1.0
                
                # Filter out irrelevant chunks below similarity threshold
                if similarity < min_similarity:
                    continue

                c_id = meta.get("chunk_id", "") if meta else ""
                if c_id:
                    seen_chunk_ids.add(c_id)

                retrieved_items.append({
                    "text": doc_text,
                    "filename": meta.get("filename", "Unknown Document") if meta else "Unknown Document",
                    "page_number": meta.get("page_number", 1) if meta else 1,
                    "chunk_id": c_id,
                    "document_id": meta.get("document_id", "") if meta else "",
                    "similarity": similarity,
                    "distance": dist
                })

        # Hybrid Filename Matching: If user query explicitly targets a filename or keyword (e.g. "notes", "time series")
        if not document_filter:
            q_clean = query.lower()
            try:
                all_metas = self.collection.get()
                existing_files = list(set(m.get("filename", "") for m in all_metas.get("metadatas", []) if m and m.get("filename")))
                matched_filenames = []
                for ef in existing_files:
                    ef_lower = ef.lower()
                    ef_stem = Path(ef_lower).stem
                    if ef_lower in q_clean or ef_stem in q_clean:
                        matched_filenames.append(ef)
                    elif len(q_clean) >= 3 and q_clean in ef_lower:
                        matched_filenames.append(ef)
                    else:
                        stem_tokens = set(re.findall(r'[a-zA-Z0-9]+', ef_stem))
                        query_tokens = set(re.findall(r'[a-zA-Z0-9]+', q_clean))
                        overlap = stem_tokens.intersection(query_tokens) - {"and", "the", "for", "with", "data", "pdf", "docx"}
                        if overlap:
                            matched_filenames.append(ef)

                for m_file in matched_filenames:
                    file_chunks = self.collection.get(where={"filename": m_file})
                    if file_chunks and file_chunks.get("documents"):
                        f_docs = file_chunks["documents"]
                        f_metas = file_chunks.get("metadatas", [{}] * len(f_docs))
                        for f_text, f_meta in zip(f_docs[:3], f_metas[:3]):
                            fc_id = f_meta.get("chunk_id", "") if f_meta else ""
                            if fc_id in seen_chunk_ids:
                                continue
                            seen_chunk_ids.add(fc_id)
                            # Prepend filename match chunks so they take precedence
                            retrieved_items.insert(0, {
                                "text": f_text,
                                "filename": f_meta.get("filename", m_file) if f_meta else m_file,
                                "page_number": f_meta.get("page_number", 1) if f_meta else 1,
                                "chunk_id": fc_id,
                                "document_id": f_meta.get("document_id", "") if f_meta else "",
                                "similarity": 0.95,  # High confidence keyword match
                                "distance": 0.05
                            })
            except Exception:
                pass

        return retrieved_items[:top_k]

    def delete_document(self, document_id: str) -> int:
        """Deletes all chunks associated with a specific document ID."""
        try:
            self.collection.delete(where={"document_id": document_id})
            return 1
        except Exception:
            return 0

    def reset_collection(self):
        """Clears all vectors in the collection."""
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )

    def count(self) -> int:
        """Returns total number of chunks stored in vector database."""
        return self.collection.count()
