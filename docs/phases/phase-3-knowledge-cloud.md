# Phase 3 — Knowledge & Cloud Burst

**Duration estimate:** Weeks 14-20
**Objective:** JARVIS can answer questions grounded in your own documents (RAG), and the "cloud burst" pattern for heavy tasks is built and proven with real TTL-based cleanup.

## Prerequisites
- Phase 2 complete: skill framework and tool loop working

## Steps

### 3.1 — Document ingestion pipeline
- [ ] Support at minimum: `.txt`, `.md`, `.pdf` (pdf text extraction via a library like `pypdf` or `pdfplumber`)
- [ ] Chunking strategy: fixed-size with overlap is a reasonable starting point (e.g. 500 tokens, 50 overlap) — revisit if retrieval quality is poor
- [ ] Embedding model: a local embedding model (not the chat LLM) — something like a small sentence-transformers model that runs comfortably alongside the main LLM's VRAM budget
- [ ] Store chunks + embeddings + source metadata in Chroma (same store as Phase 1's fact memory, different collection)

### 3.2 — Retrieval integration
- [ ] Orchestrator: on each user message, query the document vector store alongside the fact-memory store, inject top-k relevant chunks into context with source attribution
- [ ] Response should cite which document/section an answer came from, so you can verify grounding

### 3.3 — Define "large task"
- [ ] Concrete criteria — e.g.: processing more than N files, an expected runtime over X minutes, or an explicit user request for deep/multi-step work
- [ ] This is a judgment call to make once you see real usage patterns — don't over-engineer the definition before you have examples

### 3.4 — Cloud cache infrastructure
- [ ] Add MinIO to `infra/docker-compose.yml`
- [ ] `storage/cloud_cache.py`: wraps upload/download/list, tags each object with a TTL timestamp in metadata
- [ ] Scheduled cleanup job (simple cron-style task, or APScheduler within the app) that purges anything past its TTL
- [ ] Manual test: confirm an object actually disappears after its TTL, not just that the code runs

### 3.5 — Proof-of-concept large task
- [ ] Build one real "large task" skill end-to-end — e.g. "summarize all these documents": stages files in the cloud cache, processes them, returns a result, and the cache entry gets purged on schedule
- [ ] This proves the full pattern (not just each piece in isolation) before you build more large-task skills on top of it

### 3.6 — Testing
- [ ] Ingest a handful of real documents you actually want JARVIS to know, ask questions, verify grounded + correctly cited answers
- [ ] Verify cache purge job on an accelerated TTL (e.g. set TTL to 1 minute in a test) rather than waiting hours for a real test

## Done Criteria
- Ask JARVIS a question about a document you gave it — accurate, grounded answer with a source reference
- One large-task workflow runs start to finish, and its cached data is confirmed gone after the TTL window

## Flagged Unknowns Going In
- Retrieval quality with a small local embedding model vs. what you might be used to from cloud-hosted embedding APIs — may need chunking/retrieval tuning
- Where MinIO actually runs during this phase (still your dev PC) — fine for now, but worth remembering the dedicated-server migration (Phase 6) needs to carry this over too
