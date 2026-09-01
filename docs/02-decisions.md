# Decisions Log

Format: decision, options considered, what was picked, why. Append to this file as new decisions get made — don't rewrite history, add dated entries below if a decision changes later.

## Locked In

**LLM lifecycle** — Load-on-wake, unload-on-idle during dev (protects gaming perf on the B580). Switch to always-on once migrated to dedicated hardware (Phase 6).

**Remote access** — Local network only for now. Revisit later as an explicit add-on (needs auth + secure tunnel, not just a port-forward).

**Multi-user** — Single-user (Jayden) for v1. Not designing for multi-persona yet.

**Repo layout** — One monorepo, not split repos. Client (Echo Dot/Pi) code lives in its own top-level folder within the monorepo so it can be split out later if it ever needs independent deployment/versioning. Chosen because right now there's one developer and tight iteration between client and server; splitting now would add sync overhead with no payoff yet.

**Config strategy** — `.env` (gitignored) for secrets only (API keys, tokens). YAML (committed) for everything else — backend selection, model params, feature toggles, paths. See `04-config-and-secrets.md`.

**Orchestration language** — Python. Deepest ML/LLM ecosystem, and all the local-LLM tooling (llama.cpp bindings, IPEX-LLM, Whisper, vector DB clients) is Python-first.

## Home Automation Inventory (Phase 5 targets)

- **Amazon Echo Dot (salvage)** — teardown + Raspberry Pi transplant, keep mic array/speaker/enclosure, fully de-Amazon'd. Becomes the first physical client device. Detailed teardown plan TBD at Phase 4/5.
- **2x WiZ BR30 bulbs** — fully local control confirmed. JSON-over-UDP on port 38899, no cloud dependency, no account needed. `pywizlight` (Python) is the reference library.
- **Govee H6110 light strip** — LAN API (UDP/multicast) officially supported for this model, but some users report inconsistent local behavior depending on firmware. Plan: local control first (reference: `govee-lan-hass` / `govee2mqtt` protocols), fall back to Govee's free cloud API key for this one device if local control proves unreliable. This is the one spot where a cloud dependency might be unavoidable.
- **No Home Assistant instance yet** — greenfield choice, see Open Questions below.

## Still Open

- **HA vs. direct-device-control** — with only 3 lights + 1 mic/speaker, do we skip Home Assistant and write direct device-control skills, or stand up HA as an abstraction layer now so it scales if more devices get added? Decide at Phase 5, not a blocker before then.
- **Physical form factor** for any future client devices beyond the Echo Dot shell.
- **Inference backend** — llama.cpp+SYCL vs IPEX-LLM vs Ollama+Vulkan — resolved by benchmarking in Phase 0. **Resolved:** IPEX-LLM dropped early (archived by Intel Jan 2026, install index returns 403). Benchmarked llama.cpp+SYCL, llama.cpp+Vulkan, Ollama+Vulkan on Qwen2.5-7B-Instruct Q4_K_M. **Chosen: llama.cpp + Vulkan** — 411.8 t/s prompt processing, 70.4 t/s generation, 7.8GB loaded / 1.8GB unloaded, no extra runtime dependency (unlike SYCL's oneAPI requirement). Won on both speed metrics over both alternatives. Full table in `phases/phase-0-foundations.md`.
- **Model size** — 7-9B vs 12-14B, constrained by 12GB VRAM + quantization (Q4/Q5). Finalize after Phase 0 benchmarks.
- **Vector DB** — Chroma (simpler) vs Qdrant (more scalable). Leaning Chroma to start; revisit if it becomes a bottleneck.
