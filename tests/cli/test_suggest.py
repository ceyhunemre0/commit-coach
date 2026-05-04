from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner
from pytest_mock import MockerFixture

from commit_coach.cli import main


def test_suggest_prints_numbered_candidates(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-test")

    (tmp_repo / "x.txt").write_text("hi\n")
    subprocess.run(["git", "add", "x.txt"], cwd=tmp_repo, check=True, capture_output=True)

    fake_raw = '[{"type":"feat","scope":null,"subject":"add x","body":null}]'
    mocker.patch(
        "commit_coach.providers.openai_provider.OpenAIProvider.generate",
        return_value=fake_raw,
    )

    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo)], catch_exceptions=False)
    assert result.exit_code == 0
    assert "1." in result.output
    assert "feat: add x" in result.output


def test_suggest_no_staged_changes_exits_1(tmp_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-test")
    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo)])
    assert result.exit_code == 1
    assert "No staged changes" in result.output


def test_suggest_not_a_repo_exits_2(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_path)])
    assert result.exit_code == 2
    assert "Not inside a git repository" in result.output


def test_version_flag() -> None:
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_suggest_provider_override(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    (tmp_repo / "x.txt").write_text("hi\n")
    subprocess.run(["git", "add", "x.txt"], cwd=tmp_repo, check=True, capture_output=True)

    fake_raw = '[{"type":"chore","scope":null,"subject":"add x","body":null}]'
    mocker.patch(
        "commit_coach.providers.ollama_provider.OllamaProvider.generate",
        return_value=fake_raw,
    )

    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo), "--provider", "ollama"])
    assert result.exit_code == 0
    assert "chore: add x" in result.output


def test_suggest_provider_error_exits_5(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    from commit_coach.providers import ProviderError

    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-test")
    (tmp_repo / "x.txt").write_text("hi\n")
    subprocess.run(["git", "add", "x.txt"], cwd=tmp_repo, check=True, capture_output=True)

    mocker.patch(
        "commit_coach.providers.openai_provider.OpenAIProvider.generate",
        side_effect=ProviderError("boom"),
    )
    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo)])
    assert result.exit_code == 5
    assert "Provider error" in result.output


def test_suggest_parse_error_exits_6(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-test")
    (tmp_repo / "x.txt").write_text("hi\n")
    subprocess.run(["git", "add", "x.txt"], cwd=tmp_repo, check=True, capture_output=True)
    mocker.patch(
        "commit_coach.providers.openai_provider.OpenAIProvider.generate",
        return_value="this is not json at all",
    )
    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo)])
    assert result.exit_code == 6


def test_suggest_empty_suggestions_exits_6(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    """Valid JSON but no entries pass validation -> exit 6, raw response shown."""
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-test")
    (tmp_repo / "x.txt").write_text("hi\n")
    subprocess.run(["git", "add", "x.txt"], cwd=tmp_repo, check=True, capture_output=True)
    mocker.patch(
        "commit_coach.providers.openai_provider.OpenAIProvider.generate",
        return_value='[{"type":"BAD","subject":"x"}]',
    )
    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo)])
    assert result.exit_code == 6
    assert "No valid suggestions" in result.output


def test_suggest_config_error_exits_3(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Corrupt config file should produce a clean exit 3, not a traceback."""
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_path))
    (tmp_path / "config.toml").write_text("this is = not [[ valid toml")
    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_path)])
    assert result.exit_code == 3
    assert "Config error" in result.output


def test_suggest_invalid_provider_override_exits_2(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`--provider bogus` is rejected by Click's Choice before our code runs.

    Click 8.3.x emits exit 2 with "Invalid value for '--provider'" message.
    """
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo), "--provider", "bogus"])
    assert result.exit_code == 2  # Click's Choice rejection


def test_suggest_json_output_shape(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    """--json emits a parseable JSON array of structured suggestions."""
    import json

    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-test")

    (tmp_repo / "x.txt").write_text("hi\n")
    subprocess.run(["git", "add", "x.txt"], cwd=tmp_repo, check=True, capture_output=True)

    fake_raw = (
        '[{"type":"feat","scope":"core","subject":"add x","body":null},'
        '{"type":"chore","scope":null,"subject":"tidy","body":null}]'
    )
    mocker.patch(
        "commit_coach.providers.openai_provider.OpenAIProvider.generate",
        return_value=fake_raw,
    )

    runner = CliRunner()
    result = runner.invoke(
        main, ["suggest", "--cwd", str(tmp_repo), "--json"], catch_exceptions=False
    )
    assert result.exit_code == 0

    payload = json.loads(result.output)
    assert isinstance(payload, list)
    assert len(payload) == 2
    assert payload[0]["message"] == "feat(core): add x"
    assert payload[0]["type"] == "feat"
    assert payload[0]["scope"] == "core"
    assert payload[0]["subject"] == "add x"
    assert payload[1]["message"] == "chore: tidy"


def test_suggest_json_output_omits_numbered_text(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    """When --json is used, the human-readable numbered output must not be printed."""
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-test")

    (tmp_repo / "x.txt").write_text("hi\n")
    subprocess.run(["git", "add", "x.txt"], cwd=tmp_repo, check=True, capture_output=True)

    fake_raw = '[{"type":"feat","scope":null,"subject":"add x","body":null}]'
    mocker.patch(
        "commit_coach.providers.openai_provider.OpenAIProvider.generate",
        return_value=fake_raw,
    )

    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo), "--json"])
    assert result.exit_code == 0
    assert "1. feat: add x" not in result.output
