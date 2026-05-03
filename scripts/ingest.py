#!/usr/bin/env python3
"""Fetch Wikipedia articles, store in SQLite, embed locally, index in Chroma."""

from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from wikipedia_rag.chunking import chunk_text
from wikipedia_rag.config import CHUNK_OVERLAP, CHUNK_SIZE, SQLITE_PATH, WIKI_REQUEST_DELAY_SEC
from wikipedia_rag.corpus_db import clear_documents, connect, init_schema, insert_document
from wikipedia_rag.entities import ALL_PEOPLE, ALL_PLACES
from wikipedia_rag.ollama_client import embed_texts, require_embedding_model
from wikipedia_rag.vector_index import get_client, reset_collection, upsert_chunks
from wikipedia_rag.wikipedia_fetch import fetch_extract

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("ingest")


def ingest_entity(
    *,
    title: str,
    entity_type: str,
    conn,
) -> tuple[int, int]:
    page = fetch_extract(title)
    if not page.extract:
        log.warning("Empty extract for %s — skipping", title)
        return 0, 0

    doc_id = insert_document(
        conn,
        title=page.title,
        entity_type=entity_type,
        source_url=page.canonical_url,
        page_id=page.page_id,
        full_text=page.extract,
    )
    chunks = chunk_text(page.extract, CHUNK_SIZE, CHUNK_OVERLAP)
    if not chunks:
        return 1, 0

    ids = [f"d{doc_id}_c{i}" for i in range(len(chunks))]
    log.info("Embedding %d chunks for %s", len(chunks), page.title)
    embeddings = embed_texts(chunks)
    metadatas = [
        {
            "title": page.title,
            "entity_type": entity_type,
            "source_url": page.canonical_url,
            "chunk_index": i,
            "doc_id": doc_id,
        }
        for i in range(len(chunks))
    ]
    upsert_chunks(ids=ids, texts=chunks, embeddings=embeddings, metadatas=metadatas)
    return 1, len(chunks)


def main() -> int:
    p = argparse.ArgumentParser(description="Ingest Wikipedia into SQLite + Chroma")
    p.add_argument(
        "--reset",
        action="store_true",
        help="Wipe SQLite documents and recreate the Chroma collection",
    )
    args = p.parse_args()

    conn = connect(SQLITE_PATH)
    init_schema(conn)

    if args.reset:
        log.info("Resetting SQLite documents and Chroma collection")
        clear_documents(conn)
        reset_collection(get_client())

    try:
        require_embedding_model()
    except RuntimeError as e:
        log.error("%s", e)
        return 1

    docs_ok = 0
    chunks_total = 0

    for i, title in enumerate(ALL_PEOPLE):
        try:
            d, c = ingest_entity(title=title, entity_type="person", conn=conn)
            docs_ok += d
            chunks_total += c
        except Exception as e:
            log.error("Failed people ingest for %r: %s", title, e)
        if i < len(ALL_PEOPLE) - 1 and WIKI_REQUEST_DELAY_SEC > 0:
            time.sleep(WIKI_REQUEST_DELAY_SEC)

    if ALL_PLACES and ALL_PEOPLE and WIKI_REQUEST_DELAY_SEC > 0:
        time.sleep(WIKI_REQUEST_DELAY_SEC)

    for i, title in enumerate(ALL_PLACES):
        try:
            d, c = ingest_entity(title=title, entity_type="place", conn=conn)
            docs_ok += d
            chunks_total += c
        except Exception as e:
            log.error("Failed places ingest for %r: %s", title, e)
        if i < len(ALL_PLACES) - 1 and WIKI_REQUEST_DELAY_SEC > 0:
            time.sleep(WIKI_REQUEST_DELAY_SEC)

    log.info("Done. Documents ingested: %s. Chunks indexed: %s", docs_ok, chunks_total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
