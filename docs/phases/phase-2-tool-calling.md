# Phase 2 — Tool Calling

**Duration estimate:** Weeks 8-14
**Objective:** JARVIS can call functions/tools to actually do things, not just talk — the skill/tool framework built here is what every future capability (including home automation in Phase 5) plugs into.

## Prerequisites
- Phase 1 complete: orchestrator, memory, and web UI working for pure conversation

## Steps

### 2.1 — Confirm tool-calling support
- [ ] Verify the chosen model + backend supports structured tool/function calling (most modern instruct models do, but the exact JSON format and backend support varies) — test with a trivial hand-built example before building the framework around it
- [ ] If native tool-calling isn't reliably supported, fallback plan: prompt-engineered JSON output parsing (less elegant, works with any model) — decide and log which path you're on

### 2.2 — Skill framework
- [ ] `skills/base.py`: finalize the `Skill` ABC (`name`, `description`, `parameters_schema`, `execute()`) per `03-architecture.md`
- [ ] `skills/registry.py`: `@register_skill` decorator, auto-discovery that scans `skills/builtin/` and `skills/integrations/` at startup and populates the registry — no manual list to maintain
- [ ] `SkillResult` type: success/failure, output data, user-facing message

### 2.3 — Orchestrator tool loop
- [ ] Extend `core/orchestrator.py`: pass registered skills' schemas to the LLM as available tools
- [ ] On a tool-call response: validate arguments against `parameters_schema`, call `skill.execute()`, feed the result back to the model, get the final natural-language response
- [ ] Handle multi-step tool use (model calls a tool, gets a result, decides to call another tool before answering)
- [ ] Error handling: tool execution failure → structured error fed back to the model so it can inform the user or retry, not a hard crash

### 2.4 — Confirmation flow
- [ ] Add an `is_destructive: bool` flag to `Skill` — for anything that changes real-world state
- [ ] Orchestrator pauses and asks the user to confirm before executing a flagged skill
- [ ] This pattern gets reused directly in Phase 5 (turning off lights is low-stakes, but the pattern should exist before higher-stakes actions are ever added)

### 2.5 — First skills
- [ ] `get_weather` — Open-Meteo (free, no API key required) is a good first choice given the no-new-cloud-account goal
- [ ] `set_reminder` / `list_reminders` — stored in the existing DB from Phase 1
- [ ] `start_timer` — in-memory, with a callback/notification when it fires (notification mechanism TBD — could just be a message queued for next interaction, initially)
- [ ] `web_search` — flagged decision: a hosted search API (e.g. Brave Search API, has a free tier) is simplest to start; a fully self-hosted option (SearXNG) exists if avoiding any external API call matters more to you here than for weather. Worth a quick call in `02-decisions.md` when you get here.

### 2.6 — Testing
- [ ] Unit test per skill (mocked external calls)
- [ ] Integration test: full conversation → tool call → tool result → final response, using a real (or recorded) LLM call
- [ ] Test the confirmation flow explicitly with a mock destructive skill

## Done Criteria
- Ask JARVIS the weather — it calls the tool and gives a correct, current answer
- Ask it to set a reminder, later ask what your reminders are — correct
- A destructive skill triggers a confirmation step before executing
- Adding a new skill requires only adding one file to `skills/builtin/` — no other file needs editing

## Flagged Unknowns Going In
- Real-world reliability of the model's tool-call formatting at your chosen quantization level (heavier quantization can sometimes degrade structured output reliability) — test early, may push you back toward a less-aggressive quant
- Whether `web_search` stays cloud-dependent (API) or gets a self-hosted option — small decision, low cost to defer to this phase
