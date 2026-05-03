"""Paths and model defaults (override via environment variables if needed)."""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
SQLITE_PATH = DATA_DIR / "corpus.sqlite"
CHROMA_DIR = DATA_DIR / "chroma"

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
OLLAMA_EMBED_MODEL = os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text")
OLLAMA_CHAT_MODEL = os.environ.get("OLLAMA_CHAT_MODEL", "llama3.2")

CHROMA_COLLECTION = "wikipedia_chunks"

# Chunking: character windows with overlap (works without extra tokenizers).
CHUNK_SIZE = int(os.environ.get("RAG_CHUNK_SIZE", "1200"))
CHUNK_OVERLAP = int(os.environ.get("RAG_CHUNK_OVERLAP", "200"))

RETRIEVAL_TOP_K = int(os.environ.get("RAG_TOP_K", "5"))
