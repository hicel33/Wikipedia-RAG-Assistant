# Production deployment recommendations

This repository is a **course-scale, laptop-first** RAG demo. Moving it toward production would involve several layers beyond the assignment scope.

## Model serving

- **Ollama** is ideal for local development; production often uses dedicated inference (vLLM, TGI, TensorRT-LLM, or managed endpoints) with autoscaling, health checks, and request quotas.
- Pin **exact model revisions** (tags/digests) and validate upgrades with regression tests on retrieval and answer quality.

## Data and indexing

- Replace one-off Wikipedia API extracts with a **scheduled ingestion pipeline**, versioned snapshots, and deduplication by `page_id` and revision.
- Add **hybrid retrieval** (BM25 + vectors), **reranking** (cross-encoder), and **better chunking** (structure-aware or token-based with provenance to section headings).
- Store **source URLs, revision ids, and ingest timestamps** for auditability and refresh policies.

## Vector database

- Chroma is fine for demos; at scale consider **managed vector search** (with backups, access control, and multi-tenant isolation) or a search stack you already operate (e.g. OpenSearch + kNN).

## Safety and quality

- Add **citation enforcement** (answer must reference chunk ids), **confidence thresholds**, and automated evals (RAGAS-style or human rubrics).
- Implement **rate limiting**, **input sanitization**, and **abuse monitoring** for any public deployment.

## Tradeoffs (as built)

- **Keyword router** is fast but brittle; a small classifier or LLM-based intent step would be more robust.
- **Character chunking** is simple but can split mid-sentence; NLP chunking often improves retrieval.
- **Single-machine Ollama** limits throughput; latency grows linearly with concurrent users.

These steps align the prototype with reliability, observability, and governance expectations in real products.
