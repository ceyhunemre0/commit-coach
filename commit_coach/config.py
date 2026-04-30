from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Any

import tomli_w
from pydantic import ValidationError

from commit_coach.models import Config


class ConfigError(Exception):
    """Raised when the config file or env override is invalid."""


DEFAULT_CONFIG_PATH = Path.home() / ".commit-coach" / "config.toml"

ENV_OVERRIDES: dict[str, tuple[str, ...]] = {
    "COMMIT_COACH_OPENAI_API_KEY": ("openai", "api_key"),
    "COMMIT_COACH_OPENAI_MODEL": ("openai", "model"),
    "COMMIT_COACH_OLLAMA_BASE_URL": ("ollama", "base_url"),
    "COMMIT_COACH_OLLAMA_MODEL": ("ollama", "model"),
    "COMMIT_COACH_ANTHROPIC_API_KEY": ("anthropic", "api_key"),
    "COMMIT_COACH_PROVIDER": ("provider",),
}


def config_path() -> Path:
    override = os.environ.get("COMMIT_COACH_CONFIG_DIR")
    if override:
        return Path(override) / "config.toml"
    return DEFAULT_CONFIG_PATH


def load_config() -> Config:
    path = config_path()
    try:
        if path.exists():
            with path.open("rb") as f:
                data = tomllib.load(f)
            cfg = Config.model_validate(data)
        else:
            cfg = Config()
    except (tomllib.TOMLDecodeError, ValidationError, OSError) as e:
        raise ConfigError(f"Failed to load config from {path}: {e}") from e
    _apply_env_overrides(cfg)
    return cfg


def save_config(cfg: Config) -> None:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        tomli_w.dump(cfg.model_dump(exclude_none=True), f)


def set_value(cfg: Config, dotted_key: str, value: str) -> None:
    parts = dotted_key.split(".")
    target: Any = cfg
    for part in parts[:-1]:
        if not hasattr(target, part):
            raise KeyError(dotted_key)
        target = getattr(target, part)
    leaf = parts[-1]
    if not hasattr(target, leaf):
        raise KeyError(dotted_key)
    setattr(target, leaf, value)


def _apply_env_overrides(cfg: Config) -> None:
    for env_key, path_parts in ENV_OVERRIDES.items():
        val = os.environ.get(env_key)
        if val is None:
            continue
        try:
            if len(path_parts) == 1:
                setattr(cfg, path_parts[0], val)
            else:
                section = getattr(cfg, path_parts[0])
                setattr(section, path_parts[1], val)
        except ValidationError as e:
            raise ConfigError(f"Invalid value for {env_key}: {e}") from e
