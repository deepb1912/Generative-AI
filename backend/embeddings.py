"""Embedding management for LifeOps AI.

Supports:
1. ONNXMiniLM_L6_V2 (all-MiniLM-L6-v2 running on ONNX Runtime - local, fast, reliable)
2. Google Gemini Embeddings (via text-embedding-004) if enabled
"""

import sys
import types
import os
from typing import List, Any
from dotenv import load_dotenv

# Ensure opentelemetry gRPC span exporter does not trigger unused DLL load blocks
if "opentelemetry.exporter.otlp.proto.grpc.trace_exporter" not in sys.modules:
    _mock_module = types.ModuleType("opentelemetry.exporter.otlp.proto.grpc.trace_exporter")
    _mock_module.OTLPSpanExporter = None
    sys.modules["opentelemetry.exporter.otlp.proto.grpc.trace_exporter"] = _mock_module

load_dotenv()


def get_default_embedding_function():
    """Returns the ChromaDB-compatible embedding function for all-MiniLM-L6-v2."""
    from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
    return ONNXMiniLM_L6_V2()
