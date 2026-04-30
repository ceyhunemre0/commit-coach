from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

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


def test_setattr_invalid_provider_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg = Config()
    with pytest.raises(ValidationError):
        cfg.provider = "bogus"  # type: ignore[assignment]


def test_set_value_invalid_provider_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg = Config()
    with pytest.raises(ValidationError):
        set_value(cfg, "provider", "bogus")


def test_load_corrupt_toml_raises_config_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from commit_coach.config import ConfigError

    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg_file = tmp_path / "config.toml"
    cfg_file.write_text("this is not = valid = toml [[")
    with pytest.raises(ConfigError) as exc:
        load_config()
    assert str(cfg_file) in str(exc.value)


def test_invalid_env_provider_raises_config_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from commit_coach.config import ConfigError

    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("COMMIT_COACH_PROVIDER", "bogus")
    with pytest.raises(ConfigError) as exc:
        load_config()
    assert "COMMIT_COACH_PROVIDER" in str(exc.value)


def test_round_trip_preserves_non_default_provider(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    cfg = Config()
    cfg.provider = "ollama"
    save_config(cfg)
    loaded = load_config()
    assert loaded.provider == "ollama"


def test_multiple_env_overrides_apply(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-A")
    monkeypatch.setenv("COMMIT_COACH_OLLAMA_MODEL", "llama-z")
    monkeypatch.setenv("COMMIT_COACH_PROVIDER", "ollama")
    loaded = load_config()
    assert loaded.openai.api_key == "sk-A"
    assert loaded.ollama.model == "llama-z"
    assert loaded.provider == "ollama"
