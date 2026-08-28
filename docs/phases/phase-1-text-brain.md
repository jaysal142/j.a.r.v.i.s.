# Phase 1 — Text Brain

**Duration estimate:** Weeks 3-8
**Objective:** A working local text chatbot with persistent conversation history and basic memory, accessible through a web UI — the first genuinely usable version of JARVIS, text-only.

## Prerequisites
- Phase 0 complete: backend chosen, repo scaffolded, proof-of-life script working

## Steps

### 1.1 — Config & settings
- [ ] `server/jarvis_server/config.py`: loads `default.yaml` + env-specific YAML + `.env`, produces a typed `Settings` object (pydantic `BaseSettings` is a natural fit here)

### 1.2 — LLM backend integration
- [ ] `llm/base.py`: finalize the `LLMBackend` interface (from `03-architecture.md`)
- [ ] Concrete implementation for the Phase 0 winning backend
- [ ] `llm/factory.py`: reads `settings.llm.backend`, returns the right instance
- [ ] Idle-unload timer implemented here (config: `idle_unload_seconds`)

### 1.3 — Storage layer
- [ ] Choose ORM: SQLAlchemy (mature, works with SQLite now and Postgres later with minimal changes — worth using from the start even though SQLite is enough today)
- [ ] `storage/models.py`: `Conversation`, `Message`, `Fact` tables
- [ ] `storage/db.py`: engine/session setup, pointed at SQLite file for now
- [ ] Alembic (or similar) for migrations — set up now so schema changes don't mean deleting your data later

### 1.4 — Session & context management
- [ ] `core/session.py`: loads/appends conversation history, tracks token count
- [ ] Context window truncation strategy: when history exceeds the model's context window, decide between (a) simple truncation (drop oldest messages) or (b) rolling summarization (LLM summarizes dropped messages into a compact note). Recommend starting with (a) — simpler, and (b) can be added later without changing the interface

### 1.5 — Orchestrator (v1)
- [ ] `core/orchestrator.py`: receive message → build prompt from session history + system prompt → call `LLMBackend.generate()` → persist response → return
- [ ] No tool-calling yet (that's Phase 2) — pure conversation loop

### 1.6 — Basic memory (v1)
- [ ] Explicit fact storage: a lightweight pattern where the model can flag "this is worth remembering" in its response (or a simple heuristic/command), which gets embedded and stored in Chroma
- [ ] `memory/base.py` + `memory/chroma_store.py`: `upsert`/`query` per the interface in `03-architecture.md`
- [ ] Retrieval: before building the prompt, query the vector store for relevant stored facts, inject top-k into context
- [ ] Full document-based knowledge base (RAG over your files) is Phase 3, not this phase — this is just personal facts ("I prefer metric units", "my dog's name is X")

### 1.7 — API layer
- [ ] `api/routes_chat.py`: `POST /chat` (send message, get full response) and a streaming variant (SSE or WebSocket) for token-by-token output
- [ ] `GET /conversations` / `GET /conversations/{id}` for history

### 1.8 — Web UI
- [ ] Minimal chat interface — plain HTML/JS is enough to start, no need for a framework yet
- [ ] Connects to the streaming endpoint, renders tokens as they arrive
- [ ] Conversation list/switcher (even if basic)

### 1.9 — Persona
- [ ] Draft the JARVIS system prompt: tone, verbosity, how it refers to itself, boundaries
- [ ] Iterate by hand — this is a "feel" task, not a technical one, budget real time for it

### 1.10 — Testing
- [ ] pytest for `session.py` (truncation logic) and `orchestrator.py` (mocked LLM backend)
- [ ] Manual test checklist: multi-turn coherence, history persistence across restarts, fact recall

## Done Criteria
- Open the web UI, have a multi-turn conversation, close the browser, reopen — history is there
- Tell JARVIS a fact in one session, ask about it in a later session — correct recall
- LLM loads on first message of a session, unloads after the configured idle period — confirmed via logs
- pytest suite passing for core orchestration logic

## Flagged Unknowns Going In
- Actual usable context window size at your VRAM budget (larger context = more KV-cache VRAM) — may constrain how much history/memory can be injected per turn, worth measuring early in this phase
- Whether streaming works cleanly through your chosen backend's Python bindings — some have better streaming support than others
