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
- [ ] Install IPEX-LLM (Intel's official library)
- [ ] Install Ollama, confirm Vulkan backend is active for the B580
- [ ] Download one common test model in the same quantization for all three (e.g. Qwen2.5-7B-Instruct, Q4_K_M GGUF) so the comparison is apples-to-apples
- [ ] Write `scripts/benchmark_backends.py`: for each backend, measure —
  - Time-to-first-token
  - Tokens/sec sustained generation
  - Peak VRAM usage during generation
  - VRAM after unload (confirms clean unload for the load-on-wake pattern)
- [ ] Run the same 5-10 prompts (mix of short and long) against all three, record results

### 0.3 — Decision
- [ ] Pick the primary backend based on benchmark results (speed, VRAM behavior, and ease of Python integration all matter — not just raw tokens/sec)
- [ ] Log the decision + numbers in `02-decisions.md`

### 0.4 — Repo scaffold
- [ ] Create the actual folder/file structure from `03-architecture.md` (empty modules with docstrings are fine — no logic yet)
- [ ] `pyproject.toml` with base dependencies
- [ ] `config/default.yaml`, `.env.example` per `04-config-and-secrets.md`
- [ ] `infra/docker-compose.yml` stub (services added as needed in later phases)

### 0.5 — Proof of life
- [ ] A single script that: loads the chosen backend, sends one prompt, prints the response, unloads, confirms VRAM is released
- [ ] This script becomes the basis for `llm/llama_cpp_backend.py` (or whichever won) in Phase 1

## Done Criteria
- Benchmark numbers recorded for all three backends
- Backend choice logged with reasoning
- Repo pushed to GitHub matching the architecture doc's folder structure
- Proof-of-life script runs successfully end to end: load → generate → unload → VRAM confirmed released

## Flagged Unknowns Going In
- Real-world SYCL/IPEX-LLM stability on Arc B580 specifically (less battle-tested than NVIDIA/CUDA) — this is exactly why we benchmark all three rather than assuming
- Whether the chosen model's tool-calling format (needed in Phase 2) is well-supported by the winning backend — worth a quick check now even though tool-calling isn't built until Phase 2, since it could affect the backend choice
