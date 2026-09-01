# Phase 0 — Foundations

**Duration estimate:** Weeks 1-3
**Objective:** Prove the technical foundation works and get the repo scaffolded, before any feature code is written. Nothing here is user-facing — it's de-risking.

## Prerequisites
- None — this is the starting point.

## Steps

### 0.1 — Environment setup
- [ ] Install Python (3.12 recommended — current stable, good library support)
- [ ] Choose dependency manager: `uv` recommended over `pip`/`poetry` (faster, simpler lockfile, increasingly the default for new Python projects) — flag if you'd rather use something you already know
- [ ] Install Docker + Docker Compose (for Postgres/Chroma/MinIO later)
- [ ] Create the GitHub repo structure per `03-architecture.md`, commit `.gitignore` (must include `.env`, `__pycache__/`, `.venv/`, model files) **before** anything else

### 0.2 — Backend benchmarking
- [ ] Install and compile `llama.cpp` with the SYCL backend for Intel Arc
- [ ] ~~Install IPEX-LLM (Intel's official library)~~ — dropped, archived by Intel Jan 2026
- [ ] Install llama.cpp with the Vulkan backend (replaces IPEX-LLM in the comparison)
- [ ] Install Ollama, confirm Vulkan backend is active for the B580
- [ ] Download one common test model in the same quantization for all three (e.g. Qwen2.5-7B-Instruct, Q4_K_M GGUF) so the comparison is apples-to-apples
- [ ] Write `scripts/benchmark_backends.py`: for each backend, measure —
  - Time-to-first-token
  - Tokens/sec sustained generation
  - Peak VRAM usage during generation
  - VRAM after unload (confirms clean unload for the load-on-wake pattern)
- [ ] Run the same 5-10 prompts (mix of short and long) against all three, record results

### 0.3 — Decision
- [x] Pick the primary backend based on benchmark results (speed, VRAM behavior, and ease of Python integration all matter — not just raw tokens/sec)
- [x] Log the decision + numbers in `02-decisions.md`

**Chosen: llama.cpp + Vulkan.** Won on both prompt processing (411.8 t/s vs. 169.66 Ollama / 19.9 SYCL) and generation (70.4 t/s vs. 64.75 Ollama / 63.8 SYCL), with clean VRAM release and no extra runtime dependency (no oneAPI environment needed, unlike SYCL). IPEX-LLM eliminated early — archived by Intel Jan 2026. Full numbers in the table above.

### 0.4 — Repo scaffold
- [x] Create the actual folder/file structure from `03-architecture.md` (empty modules with docstrings are fine — no logic yet)
- [x] `pyproject.toml` with base dependencies
- [x] `config/default.yaml`, `.env.example` per `04-config-and-secrets.md`
- [x] `infra/docker-compose.yml` stub (services added as needed in later phases)

### 0.5 — Proof of life
- [x] A single script that: loads the chosen backend, sends one prompt, prints the response, unloads, confirms VRAM is released
- [x] This script becomes the basis for `llm/llama_cpp_backend.py` (or whichever won) in Phase 1

`server/scripts/proof_of_life.py` run successfully: `uv sync` resolved cleanly, `llama-server.exe` loaded the model, served `/v1/chat/completions` over HTTP (150.53ms prompt eval / 245.81 t/s, 365.13ms generation / 71.21 t/s — consistent with the Phase 0.2 Vulkan benchmark), returned a coherent response, and released VRAM cleanly on shutdown. Full pipeline (Python → subprocess → HTTP → GPU → teardown) confirmed end to end.

## Phase 0: COMPLETE

## Benchmark Results (live log)

Test model: Qwen2.5-7B-Instruct, Q4_K_M GGUF. Hardware: Intel Arc B580 12GB, Ryzen 5 4500, Windows 11.

| Backend | Prompt t/s | Generation t/s | VRAM loaded | VRAM after unload | Notes |
|---|---|---|---|---|---|
| llama.cpp (SYCL) | 19.9 | 63.8 | 8.1 GB | 1.7 GB | Prebuilt Windows SYCL binary, oneAPI runtime. Clean unload confirmed on exit. Detected correctly as `level_zero:gpu` device. |
| ~~IPEX-LLM~~ | — | — | — | — | **Dropped.** Intel archived IPEX-LLM Jan 2026; install index returns 403 (package no longer published). |
| llama.cpp (Vulkan) | 411.8 | 70.4 | 7.8 GB | 1.8 GB | Prebuilt Windows Vulkan binary, no oneAPI dependency. Both prompt processing (411.8 vs 19.9 t/s) and generation (70.4 vs 63.8 t/s) beat SYCL on this hardware — consistent with current ecosystem guidance favoring Vulkan on Arc post-IPEX-LLM archival. Clean unload confirmed. |
| Ollama (Vulkan, default) | 169.66 | 64.75 | 6.3 GB | 1.8 GB | Confirmed 100% GPU via `ollama ps` — the earlier compatibility worry didn't materialize. Solidly usable but behind llama.cpp+Vulkan on both metrics (server/API wrapper overhead). Default 5-min keep-alive noted — needs explicit `OLLAMA_KEEP_ALIVE`/`keep_alive` config to match our idle-unload design rather than relying on default. |

## Done Criteria
- Benchmark numbers recorded for all three backends
- Backend choice logged with reasoning
- Repo pushed to GitHub matching the architecture doc's folder structure
- Proof-of-life script runs successfully end to end: load → generate → unload → VRAM confirmed released

## Flagged Unknowns Going In
- Real-world SYCL/IPEX-LLM stability on Arc B580 specifically (less battle-tested than NVIDIA/CUDA) — this is exactly why we benchmark all three rather than assuming
- Whether the chosen model's tool-calling format (needed in Phase 2) is well-supported by the winning backend — worth a quick check now even though tool-calling isn't built until Phase 2, since it could affect the backend choice
