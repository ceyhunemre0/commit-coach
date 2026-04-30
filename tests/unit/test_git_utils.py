from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from commit_coach.git_utils import (
    GitError,  # noqa: F401 — verifies parent class exists; callers catch this type
    NoStagedChangesError,
    NotARepoError,
    get_staged_diff,
    is_git_repo,
    truncate_diff,
)


def test_is_git_repo_true(tmp_repo: Path) -> None:
    assert is_git_repo(tmp_repo) is True


def test_is_git_repo_false(tmp_path: Path) -> None:
    assert is_git_repo(tmp_path) is False


def test_get_staged_diff_returns_diff(tmp_repo: Path) -> None:
    f = tmp_repo / "a.txt"
    f.write_text("hello\n")
    subprocess.run(["git", "add", "a.txt"], cwd=tmp_repo, check=True, capture_output=True)
    diff = get_staged_diff(cwd=tmp_repo)
    assert "a.txt" in diff
    assert "+hello" in diff


def test_get_staged_diff_raises_when_no_staged(tmp_repo: Path) -> None:
    with pytest.raises(NoStagedChangesError):
        get_staged_diff(cwd=tmp_repo)


def test_get_staged_diff_raises_when_not_repo(tmp_path: Path) -> None:
    with pytest.raises(NotARepoError):
        get_staged_diff(cwd=tmp_path)


def test_truncate_diff_under_limit() -> None:
    diff = "abc"
    assert truncate_diff(diff, limit=10) == "abc"


def test_truncate_diff_over_limit_appends_marker() -> None:
    diff = "x" * 20
    result = truncate_diff(diff, limit=10)
    assert result.startswith("xxxxxxxxxx")
    assert "[diff truncated" in result
    assert len(result) <= 10 + len("\n\n[diff truncated]")
