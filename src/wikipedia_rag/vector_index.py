"""Chroma persistence: single collection + metadata filter (Option B)."""

from __future__ import annotations

import logging
from typing import Any, Literal

import chromadb
from chromadb.config import Settings

from wikipedia_rag.config import CHROMA_COLLECTION, CHROMA_DIR, RETRIEVAL_TOP_K
from wikipedia_rag.ollama_client import embed_texts

log = logging.getLogger(__name__)

EntityType = Literal["person", "place"]

_client: chromadb.PersistentClient | None = None


def get_client() -> chromadb.PersistentClient:
    """Reuse one persistent client per process (faster ingest, fewer client start hooks)."""
    global _client
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    if _client is None:
        _client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False),
        )
    return _client


def drop_client_cache() -> None:
    """Testing / rare cases: force a new PersistentClient on next get_client()."""
    global _client
    _client = None


def get_or_create_collection(client: chromadb.PersistentClient):
    return client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        metadata={"description": "Wikipedia RAG chunks (HW3)"},
    )


def reset_collection(client: chromadb.PersistentClient) -> None:
    try:
        client.delete_collection(CHROMA_COLLECTION)
    except Exception:
        pass
    get_or_create_collection(client)


def upsert_chunks(
    *,
    ids: list[str],
    texts: list[str],
    embeddings: list[list[float]],
    metadatas: list[dict[str, Any]],
) -> None:
    client = get_client()
    coll = get_or_create_collection(client)
    coll.upsert(ids=ids, documents=texts, embeddings=embeddings, metadatas=metadatas)


def query_chunks(
    query: str,
    *,
    entity_filter: EntityType | None,
    top_k: int | None = None,
) -> dict[str, Any]:
    k = top_k if top_k is not None else RETRIEVAL_TOP_K
    q_emb = embed_texts([query])[0]

    client = get_client()
    coll = get_or_create_collection(client)

    where: dict[str, Any] | None
    if entity_filter is None:
        where = None
    else:
        where = {"entity_type": entity_filter}

    result = coll.query(
        query_embeddings=[q_emb],
        n_results=k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )
    return result
