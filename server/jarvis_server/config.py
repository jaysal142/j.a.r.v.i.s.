"""
Loads config/default.yaml + config/{env}.yaml + .env into one typed Settings
object. Every other module imports `get_settings()` from here — nothing else
in the codebase reads YAML or .env directly.

Why pydantic here: a plain dict from yaml.safe_load() gives you no guarantees
about what keys exist or what type they are — a typo like `idle_unload_secnds`
in a YAML file would silently just... not be read, and you'd only find out at
runtime when the timeout doesn't behave as expected. pydantic validates the
whole structure at startup: if a required field is missing or the wrong type,
the app fails immediately with a clear error, not three layers deep into a
conversation.
"""

import os
from pathlib import Path

import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = REPO_ROOT / "config"


class LLMConfig(BaseModel):
    backend: str
    server_url: str
    model_path: str
    idle_unload_seconds: int | None
    context_window: int


class MemoryConfig(BaseModel):
    vector_store: str
    db_path: str


class CloudCacheConfig(BaseModel):
    provider: str
    ttl_hours: int


class StorageConfig(BaseModel):
    cloud_cache: CloudCacheConfig


class FeaturesConfig(BaseModel):
    voice_enabled: bool
    home_automation_enabled: bool


class Settings(BaseSettings):
    """
    The single object every other module depends on. Secrets (from .env) are
    declared as plain fields here — pydantic-settings automatically reads
    matching environment variables / .env entries for any field defined on a
    BaseSettings subclass, case-insensitively by default.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm: LLMConfig
    memory: MemoryConfig
    storage: StorageConfig
    features: FeaturesConfig

    # Secrets — populated from .env, empty string if not set
    govee_cloud_api_key: str = ""


def _load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, "r") as f:
        return yaml.safe_load(f) or {}


def _deep_merge(base: dict, override: dict) -> dict:
    """Merge override into base, recursing into nested dicts."""
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def get_settings() -> Settings:
    """
    JARVIS_ENV controls which override file gets merged in ("dev" or "prod").
    Defaults to "dev" — the safe default for local development.
    """
    env = os.environ.get("JARVIS_ENV", "dev")

    base = _load_yaml(CONFIG_DIR / "default.yaml")
    override = _load_yaml(CONFIG_DIR / f"{env}.yaml")
    merged = _deep_merge(base, override)

    # Settings() with no args triggers pydantic-settings to read .env / env vars
    # for the top-level secret fields; merged YAML fills the rest.
    return Settings(**merged)
