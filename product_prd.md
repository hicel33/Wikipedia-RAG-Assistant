# Product Requirements Document (HW3)

## Project

Local Wikipedia RAG Assistant (ChatGPT-Style Q&A)

## Objective

Deliver a simplified retrieval-augmented generation system that answers questions about famous people and places using only local resources: Wikipedia-derived documents, local embeddings, a local vector store, and a local language model. The experience should resemble a basic chat assistant while grounding answers in retrieved context and refusing when evidence is insufficient.

## Core Functional Requirements

### 1) Ingest

- Source: Wikipedia pages for user-chosen entities; persist raw or normalized text locally (e.g., SQLite or files as appropriate).
- Minimum corpus: at least 20 famous people and 20 famous places (additional entities encouraged).
- Mandatory test set (must be included for validation):
  - **People:** Albert Einstein, Marie Curie, Leonardo da Vinci, William Shakespeare, Ada Lovelace, Nikola Tesla, Lionel Messi, Cristiano Ronaldo, Taylor Swift, Frida Kahlo.
  - **Places:** Eiffel Tower, Great Wall of China, Taj Mahal, Grand Canyon, Machu Picchu, Colosseum, Hagia Sophia, Statue of Liberty, Pyramids of Giza, Mount Everest.
- Provide repeatable ingestion scripts so the instructor can rebuild the corpus from documented steps.

### 2) Chunk

- Split ingested documents into chunks suitable for retrieval.
- Define explicit chunk size and strategy (e.g., fixed token/character windows, overlap, section-aware splits).
- Design for large articles: strategy must scale beyond short stubs.

### 3) Embed and Store

- Compute embeddings **locally** (no external embedding APIs).
- Store vectors in a local vector database (recommended: Chroma).
- **Design choice (documented):** either
  - **Option A:** two collections/stores (one for people, one for places), or
  - **Option B:** one store with metadata (e.g., `type: person | place`) and filtering at query time.
- Relational or auxiliary metadata may use SQLite alongside the vector store.

### 4) Retrieve

- Input: user query (natural language).
- Output: ranked relevant chunks (and enough metadata to trace source article/section).
- **Query routing:** classify whether the question targets a person, a place, or both (simple keyword/rule-based logic is acceptable).
- Apply routing to select the correct store(s) or metadata filters before retrieval.

### 5) Generate

- Input: user query + retrieved chunks as context.
- Use a **local** LLM (no external LLM APIs; recommended via Ollama).
- Answers must be **grounded** in retrieved context, minimize hallucination, and return an explicit **“I don’t know”** (or equivalent) when the context does not support an answer.
- Optional: surface source chunks or citations alongside the answer.

### 6) Chat Interface

- Simple chat-style **UI (e.g., Streamlit) or CLI** with:
  - ask questions and receive answers;
  - optional display of retrieved context;
  - clear/reset of session or state as appropriate for the chosen UX.

## Technical Constraints

- Entire system runnable on **localhost** (model, DB, retrieval, UI).
- Prefer **language-native or lightweight building blocks** for core exercise logic rather than all-in-one frameworks that replace ingestion, chunking, routing, or RAG orchestration.
- **Recommended stack:** Python; Ollama for LLM (e.g., llama3.2 3B, Phi-3, Mistral); local embeddings (e.g., `nomic-embed-text` via Ollama or Sentence Transformers); Chroma; SQLite; Streamlit or CLI.
- **Prohibited:** external LLM or embedding APIs.

## Architecture

- **Ingestion pipeline:** fetch/normalize Wikipedia text → chunk → embed → upsert into vector store with metadata (entity name, type, source URL/title, chunk id).
- **Query path:** route query (person/place/both) → retrieve top-k chunks → assemble prompt with context → local LLM generation → optional citation payload to UI.
- **Persistence:** vector index in Chroma; structured metadata and/or ingestion bookkeeping in SQLite as needed.
- **App shell:** thin layer (Streamlit/CLI) calling shared retrieval + generation modules.

## RAG Grounding (Design Notes)

- Keep prompts that force cite-or-abstain behavior when context is missing or contradictory.
- Consider max context window limits: truncate/rerank chunks deterministically and document the policy.
- Optional evolution: streaming tokens, response caching, latency instrumentation, dual-model comparison (extension).

## Non-Functional Goals

- **Reproducibility:** README-only setup for instructor; pinned dependencies (`requirements.txt` or equivalent).
- **Clarity:** repository layout separates ingestion, indexing, and chat app entrypoints.
- **Robustness:** ingestion and embedding failures should be handled without silent corpus corruption (logs or explicit errors).
- **Quality:** retrieval should return relevant chunks for the mandatory entities and example question types (people, places, mixed comparisons).

## Deliverables

- Working codebase (public GitHub repository) containing:
  - `README.md` (install, run Ollama/model, ingest, start app, example queries).
  - `product_prd.md` (this document).
  - `recommendation.md` (production deployment perspective).
  - Ingestion scripts, vector store creation logic, chat interface implementation.
  - Demo video link (≈5 minutes: overview, live ingest + Q&A, technical choices, tradeoffs/limitations, improvements).
