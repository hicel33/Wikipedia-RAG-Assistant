"""Retrieve + grounded generation via local Ollama."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from wikipedia_rag.ollama_client import chat_completion
from wikipedia_rag.router import Route, chroma_where_filter, route_query
from wikipedia_rag.vector_index import query_chunks

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a careful assistant answering from CONTEXT only.
Rules:
- Use only facts supported by CONTEXT. If CONTEXT lacks the answer, reply exactly: I don't know.
- Do not invent names, dates, or claims.
- If the question is ambiguous, answer what CONTEXT supports and note limitations briefly.
- Keep answers concise unless the user asks for detail.
"""


@dataclass(frozen=True)
class RAGAnswer:
    answer: str
    route: Route
    contexts: list[str]
    sources: list[str]


def _format_context(blocks: list[str], metas: list[dict]) -> tuple[str, list[str]]:
    lines: list[str] = []
    sources: list[str] = []
    for i, text in enumerate(blocks, start=1):
        meta = metas[i - 1] if i - 1 < len(metas) else {}
        title = str(meta.get("title", "?"))
        url = str(meta.get("source_url", ""))
        et = str(meta.get("entity_type", ""))
        header = f"[{i}] {title} ({et})"
        if url:
            header += f" — {url}"
        lines.append(header + "\n" + text.strip())
        sources.append(header)
    return "\n\n".join(lines), sources


def answer_question(question: str, *, top_k: int | None = None) -> RAGAnswer:
    route: Route = route_query(question)
    filt = chroma_where_filter(route)

    raw = query_chunks(question, entity_filter=filt, top_k=top_k)
    docs = (raw.get("documents") or [[]])[0] or []
    metas = (raw.get("metadatas") or [[]])[0] or []

    if not docs:
        return RAGAnswer(
            answer="I don't know.",
            route=route,
            contexts=[],
            sources=[],
        )

    context_block, sources = _format_context(docs, metas)
    user = f"""QUESTION:
{question}

CONTEXT:
{context_block}

Answer the question using CONTEXT only. If CONTEXT does not contain enough information, say: I don't know."""
    reply = chat_completion(SYSTEM_PROMPT, user)
    return RAGAnswer(answer=reply, route=route, contexts=list(docs), sources=sources)
