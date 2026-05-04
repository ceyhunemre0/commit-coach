from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from commit_coach.cli import main


def test_dotenv_in_cwd_is_autoloaded(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """CLI loads variables from a .env file in the current working directory."""
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("COMMIT_COACH_OPENAI_API_KEY", raising=False)

    (tmp_path / ".env").write_text("COMMIT_COACH_OPENAI_API_KEY=sk-from-dotenv\n")
    monkeypatch.chdir(tmp_path)

    runner = CliRunner()
    result = runner.invoke(main, ["config", "show"])
    assert result.exit_code == 0
    assert "sk-from-dotenv" in result.output


def test_explicit_env_overrides_dotenv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An already-set env var must win over the value in .env."""
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-explicit")

    (tmp_path / ".env").write_text("COMMIT_COACH_OPENAI_API_KEY=sk-from-dotenv\n")
    monkeypatch.chdir(tmp_path)

    runner = CliRunner()
    result = runner.invoke(main, ["config", "show"])
    assert result.exit_code == 0
    assert "sk-explicit" in result.output
    assert "sk-from-dotenv" not in result.output


def test_missing_dotenv_does_not_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Absence of a .env file must not break the CLI."""
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("COMMIT_COACH_OPENAI_API_KEY", raising=False)
    monkeypatch.chdir(tmp_path)

    runner = CliRunner()
    result = runner.invoke(main, ["config", "show"])
    assert result.exit_code == 0
