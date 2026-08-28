# Architecture & Framework Design

This is the code-level companion to `00-vision.md`. It defines the folder structure and the base-class patterns every subsystem follows, so that swapping a backend (e.g. `llama.cpp` → `IPEX-LLM`) or adding a new capability (a new skill, a new device integration) never requires touching orchestration code.

## Design Principles

1. **Adapter pattern for every swappable backend.** LLM inference, memory storage, vector search, STT, TTS, and device control each get an abstract base (a `Protocol` or `ABC`). The orchestrator only ever talks to the abstract interface, never a concrete implementation. This is what makes "swap llama.cpp for IPEX-LLM" a config change instead of a rewrite.
2. **Config-driven wiring.** Which concrete implementation gets used is decided by a `factory.py` in each subsystem, reading a string from YAML config (e.g. `llm.backend: "llama_cpp"`). No implementation names hardcoded in orchestration logic.
3. **Registry pattern for skills/tools.** New skills self-register with a decorator. Adding a capability means adding one file to `skills/`, not editing a central list.
4. **Keep it as simple as it can be, not simpler.** No heavyweight event bus or message queue yet — that's real complexity that a single-user, single-process assistant doesn't need. The interfaces are designed so we *could* introduce one later (e.g. if voice + text need to run as separate processes) without a rewrite, but we don't pay that cost now.
5. **Secrets never in code.** Anything sensitive is read from `.env` via `config.py`, never imported directly in feature code.

## Repo Structure

```
jarvis/
├── README.md
├── docs/                        # this doc set
├── pyproject.toml
├── .env.example                 # template for secrets — real .env is gitignored
├── config/
│   ├── default.yaml              # base settings, safe to commit
│   ├── dev.yaml                  # overrides for your dev PC
│   └── prod.yaml                 # overrides for the future dedicated server
│
├── server/                       # the "brain" — main deployable service
│   └── jarvis_server/
│       ├── main.py               # FastAPI app entrypoint
│       ├── config.py             # loads YAML + .env into a typed Settings object
│       │
│       ├── core/
│       │   ├── orchestrator.py   # the conversation loop; ties LLM+memory+skills together
│       │   └── session.py        # per-conversation state, context window management
│       │
│       ├── llm/
│       │   ├── base.py           # LLMBackend interface
│       │   ├── llama_cpp_backend.py
│       │   ├── ipex_llm_backend.py
│       │   └── factory.py        # get_llm_backend(settings) -> LLMBackend
│       │
│       ├── memory/
│       │   ├── base.py           # MemoryStore / VectorStore interfaces
│       │   ├── sqlite_store.py
│       │   ├── chroma_store.py
│       │   └── factory.py
│       │
│       ├── skills/
│       │   ├── base.py           # Skill ABC + @register_skill decorator
│       │   ├── registry.py       # auto-discovers registered skills at startup
│       │   ├── builtin/          # weather.py, reminders.py, web_search.py, timers.py
│       │   └── integrations/     # wiz_lights.py, govee_strip.py (Phase 5)
│       │
│       ├── voice/                # Phase 4 — stubbed out now, filled in later
│       │   ├── stt/base.py
│       │   ├── tts/base.py
│       │   └── wakeword/base.py
│       │
│       ├── storage/
│       │   ├── models.py         # DB models: conversations, messages, facts
│       │   ├── db.py             # connection/session management
│       │   └── cloud_cache.py    # MinIO client + TTL cleanup job
│       │
│       ├── api/
│       │   ├── routes_chat.py
│       │   └── routes_admin.py
│       │
│       └── utils/
│           └── logging.py
│   ├── tests/                    # mirrors the package structure above
│   └── scripts/
│       ├── benchmark_backends.py # Phase 0 benchmarking script
│       └── download_model.py
│
├── client/                       # Phase 4+ — future Echo Dot/Pi client
│   └── jarvis_client/
│       ├── audio_capture.py
│       ├── wakeword_listener.py
│       └── stream_to_server.py
│
├── web-ui/                       # Phase 1 chat UI
│
└── infra/
    └── docker-compose.yml        # postgres / chroma / minio, local services
```

**Why `server/` and `client/` as separate top-level folders inside one repo:** each gets its own `pyproject.toml`/dependencies (the client needs audio libraries, not an LLM runtime), so if it ever needs to be split into its own repo, it's already isolated — you'd just move the folder.

## Base Class Contracts

These are the shapes every implementation must follow. Actual code gets written when we hit each phase, but pinning the interface now means every future implementation slots in without touching the orchestrator.

**LLM backend** (`llm/base.py`) — every inference engine (llama.cpp, IPEX-LLM, and anything you add later) implements this:
```python
class LLMBackend(Protocol):
    async def load(self) -> None: ...
    async def unload(self) -> None: ...
    async def is_loaded(self) -> bool: ...
    async def generate(
        self, messages: list[Message], tools: list[ToolSpec] | None = None
    ) -> LLMResponse: ...
```

**Skills/tools** (`skills/base.py`) — every capability (weather, reminders, a light switch) implements this and self-registers:
```python
class Skill(ABC):
    name: str
    description: str
    parameters_schema: dict  # JSON schema, used for tool-calling

    @abstractmethod
    async def execute(self, **kwargs) -> SkillResult: ...

@register_skill
class WeatherSkill(Skill):
    name = "get_weather"
    ...
```

**Memory / vector store** (`memory/base.py`) — swappable between SQLite-only, Chroma, Qdrant, etc:
```python
class VectorStore(Protocol):
    async def upsert(self, id: str, text: str, metadata: dict) -> None: ...
    async def query(self, text: str, top_k: int = 5) -> list[MemoryHit]: ...
```

**Device integration** (`skills/integrations/`) — each smart device is just a `Skill` under the hood, so a light switch and a weather lookup are handled identically by the orchestrator:
```python
@register_skill
class WizLightSkill(Skill):
    name = "control_wiz_light"
    ...
```

Voice (`voice/stt/base.py`, `voice/tts/base.py`, `voice/wakeword/base.py`) follow the same pattern — defined now as empty interfaces so Phase 1-3 code never assumes voice doesn't exist, filled in at Phase 4.

## Config Flow

1. `config/default.yaml` — checked into git, safe values (which backend, model name, timeouts, feature flags)
2. `config/dev.yaml` / `config/prod.yaml` — environment-specific overrides, also committed (no secrets in either)
3. `.env` — gitignored, holds only secrets (Govee cloud API key, any future tokens)
4. `server/jarvis_server/config.py` loads YAML + `.env` into one typed `Settings` object at startup; every subsystem's `factory.py` reads from `Settings`, never from raw files directly

See `04-config-and-secrets.md` for the concrete setup.
