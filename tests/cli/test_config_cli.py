from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from commit_coach.cli import main


def test_config_set_and_get(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    runner = CliRunner()
    r1 = runner.invoke(main, ["config", "set", "openai.api_key", "sk-x"])
    assert r1.exit_code == 0
    r2 = runner.invoke(main, ["config", "get", "openai.api_key"])
    assert r2.exit_code == 0
    assert "sk-x" in r2.output


def test_config_show_lists_keys(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    runner = CliRunner()
    runner.invoke(main, ["config", "set", "provider", "ollama"])
    r = runner.invoke(main, ["config", "show"])
    assert r.exit_code == 0
    assert "provider" in r.output
    assert "ollama" in r.output


def test_config_get_unknown_key_exits_3(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    runner = CliRunner()
    r = runner.invoke(main, ["config", "get", "nope.nope"])
    assert r.exit_code == 3


def test_config_set_unknown_key_exits_3(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    runner = CliRunner()
    r = runner.invoke(main, ["config", "set", "nope.nope", "x"])
    assert r.exit_code == 3


def test_config_set_invalid_provider_value_exits_3(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Setting provider to an invalid value should fail with exit 3, not crash."""
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    runner = CliRunner()
    r = runner.invoke(main, ["config", "set", "provider", "bogus"])
    assert r.exit_code == 3


def test_config_get_top_level_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Single-segment key (no dot) should work for top-level fields."""
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    runner = CliRunner()
    r = runner.invoke(main, ["config", "get", "provider"])
    assert r.exit_code == 0
    assert "openai" in r.output  # default provider
