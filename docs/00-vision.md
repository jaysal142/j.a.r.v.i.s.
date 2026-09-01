# Vision

**Owner:** Jayden Salgado
**Target:** Working v1.0 in ~12 months
**Core principle:** Fully self-hosted, no data leaves your infrastructure except explicitly-approved, time-boxed cloud caching for heavy tasks.

A self-hosted, voice-and-text conversational assistant that:
- Runs on your own hardware, using open-weight LLMs (no OpenAI/Anthropic/Google API calls)
- Handles simple tasks/routines/knowledge lookups entirely locally
- Can "burst" to your own cloud storage for heavy/long-running tasks, auto-purging data after
- Eventually controls smart home devices, manages calendar/reminders, and holds real conversation like Claude/GPT voice mode
- Starts on your dev PC, migrates to dedicated hardware later

## System Architecture (5 subsystems)

```
┌─────────────────────────────────────────────────────────┐
│                     CLIENT LAYER                          │
│  (text chat UI now → mic/speaker device later)            │
└───────────────────────┬───────────────────────────────────┘
                         │ WebSocket / HTTP
┌───────────────────────▼───────────────────────────────────┐
│                 ORCHESTRATION LAYER                        │
│  - Conversation manager (session, context window)          │
│  - Tool/function-call router                                │
│  - Memory manager (short + long term)                       │
└──────┬──────────────────┬──────────────────┬───────────────┘
       │                  │                  │
┌──────▼──────┐   ┌───────▼───────┐   ┌──────▼──────────┐
│  LLM SERVER  │   │  LOCAL STORE   │   │  TOOLS/SKILLS   │
│ llama.cpp    │   │  SQLite/Postgres│   │ Home Assistant  │
│ (SYCL, Arc)  │   │  Vector DB      │   │ Calendar        │
│              │   │  (Chroma/Qdrant)│   │ Web search       │
└──────────────┘   └────────────────┘   │ Custom skills    │
                                          └──────────────────┘
                    ┌────────────────┐
                    │ CLOUD CACHE     │  ← only for heavy/long tasks
                    │ (self-hosted    │    auto-purge after TTL
                    │ MinIO or S3)    │
                    └────────────────┘
```

See `01-roadmap.md` for phasing, `02-decisions.md` for locked-in choices, and `03-architecture.md` for the code-level framework design.
