from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from pytest_mock import MockerFixture

from commit_coach.cli import main


def test_full_suggest_flow_with_mocked_provider(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-int")

    (tmp_repo / "module.py").write_text("def foo():\n    return 1\n")
    (tmp_repo / "README.md").write_text("# Project\n")
    subprocess.run(["git", "add", "."], cwd=tmp_repo, check=True, capture_output=True)

    fake_raw = (
        '[{"type":"feat","scope":"core","subject":"add foo helper",'
        '"body":"introduces a single-purpose helper used by callers"},'
        '{"type":"docs","scope":null,"subject":"add initial README","body":null},'
        '{"type":"chore","scope":null,"subject":"scaffold project structure","body":null}]'
    )
    mocker.patch(
        "commit_coach.providers.openai_provider.OpenAIProvider.generate",
        return_value=fake_raw,
    )

    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo)])
    assert result.exit_code == 0
    assert "1. feat(core): add foo helper" in result.output
    assert "2. docs: add initial README" in result.output
    assert "3. chore: scaffold project structure" in result.output


def test_full_suggest_flow_with_truncation(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    monkeypatch.setenv("COMMIT_COACH_CONFIG_DIR", str(tmp_repo))
    monkeypatch.setenv("COMMIT_COACH_OPENAI_API_KEY", "sk-int")

    huge = "x" * 20000
    (tmp_repo / "big.txt").write_text(huge)
    subprocess.run(["git", "add", "."], cwd=tmp_repo, check=True, capture_output=True)

    captured: dict[str, str] = {}

    def fake_generate(self: Any, diff: str, *, n: int = 3) -> str:
        captured["diff"] = diff
        return '[{"type":"chore","scope":null,"subject":"add big file","body":null}]'

    mocker.patch(
        "commit_coach.providers.openai_provider.OpenAIProvider.generate",
        fake_generate,
    )

    runner = CliRunner()
    result = runner.invoke(main, ["suggest", "--cwd", str(tmp_repo)])
    assert result.exit_code == 0
    assert "[diff truncated]" in captured["diff"]
    assert len(captured["diff"]) <= 8000 + len("\n\n[diff truncated]")
