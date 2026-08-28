# Phase 7 — Buffer / Hardening

**Duration estimate:** Weeks 48-52
**Note:** Outlined at lower detail — full spec written when this phase starts.

## Objective
Treat this as launch-readiness: the buffer for whatever slipped, plus a deliberate security and reliability pass before calling v1.0 done.

## Key Steps (outline)
- Security review: API auth (even on local network, don't leave it wide open), review any point where a device/service is reachable beyond your own network
- Backup strategy: what gets backed up (conversation DB, vector stores, config), how often, where to (a second local drive at minimum, encrypted off-site backup if you want real disaster recovery)
- Documentation pass: update all `docs/` files to reflect what actually got built vs. what was planned (the plan will have drifted — that's expected and fine, just keep the docs honest)
- Absorb overflow from earlier phases — this slot exists because a 12-month solo project on genuinely new territory (SYCL/IPEX-LLM, voice latency tuning, hardware teardown) will have at least one phase that runs long

## Done Criteria (outline)
- v1.0: JARVIS handles a full day of real personal use — conversation, tools, documents, voice, home automation — without you touching code, running on dedicated hardware, with backups verified restorable

## Flagged Unknowns
- Which earlier phase actually needed this buffer — unknowable now, that's the point of having it
