"""SQLite backing store for ingested articles (metadata + full text)."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class DocumentRow:
    id: int
    title: str
    entity_type: str
    source_url: str
    page_id: int
    char_len: int


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            source_url TEXT NOT NULL,
            page_id INTEGER NOT NULL,
            full_text TEXT NOT NULL,
            fetched_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_documents_title ON documents(title);
        CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(entity_type);
        """
    )
    conn.commit()


def insert_document(
    conn: sqlite3.Connection,
    *,
    title: str,
    entity_type: str,
    source_url: str,
    page_id: int,
    full_text: str,
) -> int:
    now = datetime.now(timezone.utc).isoformat()
    cur = conn.execute(
        """
        INSERT INTO documents (title, entity_type, source_url, page_id, full_text, fetched_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (title, entity_type, source_url, page_id, full_text, now),
    )
    conn.commit()
    return int(cur.lastrowid)


def clear_documents(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM documents")
    conn.commit()
