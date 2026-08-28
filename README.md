# JARVIS — Self-Hosted Personal AI Assistant

A self-hosted, voice-and-text conversational assistant, built from the ground up to avoid third-party LLM APIs. Open-weight models, local inference, and local storage for everyday tasks; self-hosted cloud caching (time-boxed, auto-purged) only for heavy tasks that need it.

**Status:** Planning / Phase 0

## Docs

- [`docs/00-vision.md`](docs/00-vision.md) — what this is and the high-level architecture
- [`docs/01-roadmap.md`](docs/01-roadmap.md) — phased build plan, Phase 0 through Phase 7
- [`docs/02-decisions.md`](docs/02-decisions.md) — decisions log (append as new calls get made)
- [`docs/03-architecture.md`](docs/03-architecture.md) — code-level framework design: folder structure, base-class contracts, how new backends/skills/devices plug in
- [`docs/04-config-and-secrets.md`](docs/04-config-and-secrets.md) — config file setup (YAML + `.env`)
- [`docs/phases/`](docs/phases/) — full step-by-step build spec per phase (goals, tasks, done-criteria, flagged unknowns). Phases 0-3 are fully detailed now; Phases 4-7 are outlined and get full detail as each one starts.

## Repo Layout

```
server/     the "brain" — FastAPI service, LLM orchestration, memory, skills
client/     future physical client device (Echo Dot → Raspberry Pi transplant)
web-ui/     chat UI
infra/      docker-compose for local services (postgres, chroma, minio)
config/     YAML settings (committed, no secrets)
docs/       planning + architecture docs
```

## Hardware

- Dev: Intel Arc B580 (12GB VRAM), local PC
- Prod: dedicated server, TBD (Phase 6)

## Principles

1. No third-party LLM APIs — open-weight models only, run locally
2. Config-driven, adapter-pattern architecture — every backend (LLM engine, memory store, voice engine, device integration) is swappable without touching orchestration code
3. Secrets never in code or committed config — `.env` only, gitignored from commit one
4. Local-first for storage; cloud caching is opt-in, scoped, and time-limited
