# Config & Secrets

## Why two systems instead of one

- **YAML** — structured, nested, comfortable for things like "which LLM backend, with which parameters." Committed to git so the whole config is visible and versioned.
- **.env** — flat key=value, the standard place secrets go, gitignored by default so they can never accidentally get committed.

Mixing them (secrets in YAML, or settings scattered across many env vars) is the more common mistake — it either leaks secrets into git or makes structured settings unreadable as a wall of `JARVIS_LLM_BACKEND_TEMPERATURE=0.7`-style env vars.

## Files

```
.env.example      # committed — template showing which keys are needed, no real values
.env               # gitignored — your real secrets, created locally, never pushed
config/default.yaml
config/dev.yaml
config/prod.yaml
```

`.gitignore` must include `.env` from day one (before any secret is ever added) — set this up in the very first commit.

## Example: `.env.example`

```
# Copy this file to .env and fill in real values. Never commit .env itself.
GOVEE_CLOUD_API_KEY=
```

## Example: `config/default.yaml`

```yaml
llm:
  backend: llama_cpp        # llama_cpp | ipex_llm | ollama
  model_path: models/qwen2.5-7b-instruct-q4_k_m.gguf
  idle_unload_seconds: 300   # unload from VRAM after 5 min idle

memory:
  vector_store: chroma
  db_path: data/jarvis.db

storage:
  cloud_cache:
    provider: minio
    ttl_hours: 48

features:
  voice_enabled: false        # flips on at Phase 4
  home_automation_enabled: false  # flips on at Phase 5
```

`config/dev.yaml` and `config/prod.yaml` only need to contain the keys that differ from `default.yaml` (e.g. `prod.yaml` sets `llm.idle_unload_seconds: null` since Phase 6 makes the LLM always-on).

## How code reads this

`server/jarvis_server/config.py` loads `default.yaml`, merges in `dev.yaml`/`prod.yaml` based on an environment variable (e.g. `JARVIS_ENV=dev`), and merges in `.env` for secrets — producing one `Settings` object the rest of the app imports. No other file reads YAML or `.env` directly.
