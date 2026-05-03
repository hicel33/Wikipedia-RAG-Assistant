"""HTTP client for Ollama embeddings and chat (local, no cloud APIs)."""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from typing import Any

from wikipedia_rag.config import OLLAMA_CHAT_MODEL, OLLAMA_EMBED_MODEL, OLLAMA_HOST

log = logging.getLogger(__name__)


def list_local_models(timeout: float = 10.0) -> list[str]:
    url = OLLAMA_HOST.rstrip("/") + "/api/tags"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.URLError as e:
        raise RuntimeError(
            f"Cannot reach Ollama at {OLLAMA_HOST}. Is Ollama running? ({e})"
        ) from e
    data = json.loads(raw)
    models = data.get("models") or []
    out: list[str] = []
    for m in models:
        name = m.get("name")
        if isinstance(name, str):
            out.append(name)
    return out


def require_embedding_model(model: str | None = None) -> None:
    """Fail fast with a clear message if the embed model was never pulled."""
    model = model or OLLAMA_EMBED_MODEL
    base = model.split(":")[0]
    available = {n.split(":")[0] for n in list_local_models()}
    if base not in available:
        raise RuntimeError(
            f'Ollama has no embedding model matching {model!r}. '
            f"Install with: ollama pull {base}"
        )


def _post(path: str, payload: dict[str, Any], timeout: float = 300.0) -> dict[str, Any]:
    url = OLLAMA_HOST.rstrip("/") + path
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace") if e.fp else ""
        raise RuntimeError(f"Ollama HTTP {e.code} for {path}: {err_body}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(
            f"Cannot reach Ollama at {OLLAMA_HOST}. Is `ollama serve` running? ({e})"
        ) from e
    return json.loads(raw)


def embed_texts(texts: list[str], model: str | None = None) -> list[list[float]]:
    model = model or OLLAMA_EMBED_MODEL
    out: list[list[float]] = []
    for i, t in enumerate(texts):
        data = _post("/api/embeddings", {"model": model, "prompt": t}, timeout=120.0)
        vec = data.get("embedding")
        if not isinstance(vec, list):
            raise RuntimeError(f"Unexpected embeddings response for item {i}")
        out.append(vec)
    return out


def chat_completion(system: str, user: str, model: str | None = None) -> str:
    model = model or OLLAMA_CHAT_MODEL
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
    }
    data = _post("/api/chat", payload, timeout=300.0)
    msg = data.get("message") or {}
    content = msg.get("content")
    if not isinstance(content, str):
        raise RuntimeError(f"Unexpected chat response: {data!r}")
    return content.strip()
