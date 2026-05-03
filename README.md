# Wikipedia RAG Assistant (BLG483E — Project 3)

Local retrieval-augmented generation over English Wikipedia extracts: **Chroma** for vectors, **SQLite** for article text, **Ollama** for local embeddings and chat. No external LLM or embedding APIs.

## Prerequisites

### 1) Python 3.10+

Use a virtual environment (recommended).

### 2) Ollama (local models)

Download and install Ollama for your OS: [https://ollama.com/](https://ollama.com/)

After installation, ensure the Ollama app/service is running (it listens on `127.0.0.1:11434` by default).

Pull the models used by this project:

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

Optional: use other chat models supported by Ollama (e.g. `phi3`, `mistral`) by setting:

```bash
set OLLAMA_CHAT_MODEL=mistral
```

(Use `export` instead of `set` on macOS/Linux.)

## Install Python dependencies

From this repository root:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

(On macOS/Linux: `source .venv/bin/activate`.)

## Ingest Wikipedia data

This downloads article extracts via the public MediaWiki API (no extra API keys), chunks them (default **1200** characters, **200** overlap), embeds with **nomic-embed-text**, and writes:

- `data/corpus.sqlite` — full text + metadata  
- `data/chroma/` — vector index (single collection, `entity_type` = `person` | `place`)

First-time (or full rebuild):

```bash
python scripts/ingest.py --reset
```

Re-running **without** `--reset` appends new SQLite rows and may duplicate vectors if you re-ingest the same titles; prefer `--reset` for a clean index.

**Requirements:** Ollama must be running **before** ingest, because embeddings are computed locally through Ollama.

## Run the chat UI

```bash
streamlit run app.py
```

In the app:

- Ask questions about the ingested people/places.
- Toggle **Show retrieved context** to inspect chunks used for grounding.
- Use **Clear chat** to reset the conversation.

## Example queries

- Who was Albert Einstein and what is he known for?
- Where is the Eiffel Tower located?
- Compare Lionel Messi and Cristiano Ronaldo.
- Which famous place is located in Turkey?
- Who is the president of Mars? (expect **I don't know.**)

## Project layout

| Path | Role |
|------|------|
| `scripts/ingest.py` | Wikipedia fetch → SQLite + Chroma |
| `src/wikipedia_rag/` | Chunking, routing, RAG, Ollama HTTP client |
| `app.py` | Streamlit interface |
| `data/` | Created at runtime (ignored by git) |

## Design notes (course alignment)

- **Chunking:** fixed character windows with overlap; no extra tokenizer dependency.
- **Vector store:** **Option B** — one Chroma collection with `entity_type` metadata and query-time filtering based on a simple keyword router.
- **Grounding:** system prompt instructs the model to answer only from retrieved context and to say **I don't know** when context is insufficient.

## Troubleshooting

| Issue | What to check |
|--------|----------------|
| `Cannot reach Ollama` | Ollama installed, service running, models pulled |
| Empty or poor answers | Re-run `ingest.py --reset`; verify titles exist on English Wikipedia |
| Slow ingest | Normal: one embedding request per chunk via Ollama |

## License / academic use

Built for coursework; Wikipedia content is subject to Wikipedia’s terms and CC BY-SA where applicable.
