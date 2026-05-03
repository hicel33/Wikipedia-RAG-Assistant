# Wikipedia RAG Assistant (BLG483E — Project 3)

Local retrieval-augmented generation over English Wikipedia extracts: **Chroma** for vectors, **SQLite** for article text, **Ollama** for local embeddings and chat. No external LLM or embedding APIs.

## Run the app (terminal checklist)

Do these **in order** from the repository root (the folder that contains `app.py` and `requirements.txt`).

**1. Start Ollama** (leave the Ollama app running in the background).

**2. Pull models** (once per machine):

```bash
ollama pull nomic-embed-text
ollama pull llama3.2
```

**3. Python environment and dependencies** (Windows PowerShell or Command Prompt). First `cd` into this project folder (where `README.md` lives):

```powershell
cd path\to\Wikipedia-RAG-Assistant
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

On **macOS or Linux**, use `source .venv/bin/activate` instead of `.\.venv\Scripts\activate`.

**4. Build the index** (needs network for Wikipedia; first run may take a long time):

```powershell
python scripts/ingest.py --reset
```

**5. Launch the chat UI**:

```powershell
streamlit run app.py
```

Your browser should open to the Streamlit app (or follow the URL printed in the terminal). If a step fails, see **Troubleshooting** below.

## Prerequisites

### 1) Python 3.10+

Use a virtual environment (recommended).

### 2) Ollama (local models)

Download and install Ollama for your OS: [https://ollama.com/](https://ollama.com/)

After installation, ensure the Ollama app/service is running (it listens on `127.0.0.1:11434` by default).

Pull **both** models before ingestion (the embed model is required for `ingest.py`; the chat model is required for the Streamlit app):

```bash
ollama pull nomic-embed-text
ollama pull llama3.2
```

If ingest fails with `model "nomic-embed-text" not found`, the embedding model was not pulled yet—run `ollama pull nomic-embed-text` and try again.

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

Wikipedia may return **HTTP 429** if requests are too fast. This project waits **~1.5s** between articles by default. If you still see 429 errors, slow down further:

```bash
set WIKI_REQUEST_DELAY_SEC=3
python scripts/ingest.py --reset
```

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
| `model "nomic-embed-text" not found` | Run `ollama pull nomic-embed-text`; confirm `ollama list` shows it |
| Wikipedia `429 Too Many Requests` | Wait a few minutes, then re-run ingest; increase `WIKI_REQUEST_DELAY_SEC` (see above) |
| Chroma `capture() takes 1 positional argument` | Reinstall deps: `requirements.txt` pins **posthog 2.x** (Chroma 0.5.x is incompatible with PostHog 7.x) |
| Empty or poor answers | Re-run `ingest.py --reset`; verify titles exist on English Wikipedia |
| Slow ingest | Normal: one embedding request per chunk via Ollama |

## License / academic use

Built for coursework; Wikipedia content is subject to Wikipedia’s terms and CC BY-SA where applicable.
