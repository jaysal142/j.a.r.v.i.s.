# Phase 6 — Dedicated Hardware Migration

**Duration estimate:** Weeks 40-48
**Note:** Outlined at lower detail — full spec written when this phase starts (hardware market and your budget will inform the actual spec choice).

## Objective
Move JARVIS off your personal PC onto dedicated hardware, and flip the LLM lifecycle from load-on-wake to always-on.

## Key Steps (outline)
- Spec the dedicated server (GPU choice matters most — revisit whether to stay Intel Arc or switch ecosystems based on 6+ months of real experience with SYCL/IPEX-LLM stability)
- Migrate: LLM serving, orchestrator service, Postgres (likely time to move off SQLite at this point if usage has grown), Chroma, MinIO
- Update `config/prod.yaml`: `idle_unload_seconds: null` (or equivalent always-on setting)
- Point the client device(s) at the new server address
- Load-test: confirm the dedicated hardware actually handles always-on serving without issues your dev PC's load-on-wake pattern was masking

## Done Criteria (outline)
- JARVIS fully operational from the dedicated server, personal PC no longer involved at all
- Always-on LLM serving confirmed stable over a multi-day period

## Flagged Unknowns
- Actual hardware budget/availability at this point in the timeline — genuinely can't plan this precisely 8+ months out
