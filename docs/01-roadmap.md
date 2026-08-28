# Phased Roadmap

This is the high-level summary. Full step-by-step specs (concrete tasks, done-criteria, flagged unknowns) live in [`phases/`](phases/) — one file per phase.

### Phase 0 — Foundations (Weeks 1-3)
- Benchmark llama.cpp (SYCL) vs IPEX-LLM vs Ollama(Vulkan) on the B580
- Pick a starter model (7-9B quantized, e.g. Qwen2.5-7B-Instruct or Llama-3.1-8B, Q4_K_M)
- Get raw inference working from a script — confirm tokens/sec is usable
- Lock in repo structure and framework skeleton (this doc set)

### Phase 1 — Text Brain (Weeks 3-8)
**Goal: a working text chatbot with memory, deployed as a local web app**
- FastAPI backend wrapping the LLM server
- Conversation persistence in SQLite/Postgres (per-session history)
- Basic long-term memory: extract/store facts about you, retrieve relevant ones into context (simple RAG with a vector DB)
- Minimal web chat UI
- System prompt / persona design ("JARVIS" personality)

### Phase 2 — Tool Calling (Weeks 8-14)
**Goal: the assistant can *do* things, not just talk**
- Implement function/tool-calling loop (model requests a tool → you execute it → feed result back)
- Start with low-stakes tools: weather lookup, web search, reminders/notes, timers
- Skill abstraction so adding new tools later is plug-and-play (see 03-architecture.md)
- Error handling / confirmation flow for anything destructive

### Phase 3 — Knowledge & Cloud Burst (Weeks 14-20)
- Local knowledge base: documents, notes, personal data → chunked + embedded into vector DB
- Define what counts as a "large task" (e.g. processing many files, long research jobs)
- Stand up self-hosted object storage (MinIO)
- TTL/cleanup job to purge cached task data after N hours/days

### Phase 4 — Voice I/O (Weeks 20-30)
- STT: local Whisper (whisper.cpp, faster-whisper)
- TTS: Piper or Coqui/XTTS
- Wake word: openWakeWord or Porcupine (local, lightweight)
- Echo Dot teardown + Raspberry Pi transplant, becomes the first physical client device
- Latency budget planning (wake word → STT → LLM → TTS → playback needs to feel snappy)

### Phase 5 — Home Automation & Polish (Weeks 30-40)
- Decide HA vs. direct-device-control (see 02-decisions.md)
- WiZ bulbs (local UDP) + Govee strip (local UDP, cloud fallback) integrations
- Calendar/email integrations (self-hosted where possible, or read-only API access to your own accounts)
- Personality/UX polish, error recovery, "are you sure?" confirmations for real-world actions

### Phase 6 — Dedicated Hardware Migration (Weeks 40-48)
- Spec and build/buy the dedicated server
- Migrate LLM serving + orchestration + storage
- Switch LLM lifecycle from load-on-wake to always-on
- Client devices now just talk to the server over your home network

### Phase 7 — Buffer / Hardening (Weeks 48-52)
- Security pass (auth on your APIs, network segmentation, especially if anything is internet-facing)
- Backup strategy for local + cloud data
- Documentation pass for future-you
