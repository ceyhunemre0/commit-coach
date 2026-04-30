from __future__ import annotations

from pathlib import Path

import pytest

from commit_coach.config import (
    DEFAULT_CONFIG_PATH,
    config_path,
    load_config,
    save_config,
    set_value,
)
from commit_coach.models import Config


def test_default_config_has_openai_provider() -> None:
    cfg = Config()
    assert cfg.provider == "openai"
    assert cfg.openai.model == "gpt-4o-mini"
    assert cfg.openai.api_key is None


def test_save_and_load_round_trip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg = Config()
    cfg.openai.api_key = "sk-test"
    save_config(cfg)
    loaded = load_config()
    assert loaded.openai.api_key == "sk-test"


def test_load_missing_file_returns_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg = load_config()
    assert cfg.provider == "openai"


def test_env_var_overrides_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg = Config()
    cfg.openai.api_key = "sk-from-file"
    save_config(cfg)
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-from-env")
    loaded = load_config()
    assert loaded.openai.api_key == "sk-from-env"


def test_set_value_dotted_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg = Config()
    set_value(cfg, "openai.api_key", "sk-new")
    assert cfg.openai.api_key == "sk-new"


def test_set_value_unknown_key_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg = Config()
    with pytest.raises(KeyError):
        set_value(cfg, "unknown.field", "x")


def test_default_config_path_in_home(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("COMMIT_COACH_CONFIG_DIR", raising=False)
    p = config_path()
    assert p == DEFAULT_CONFIG_PATH
