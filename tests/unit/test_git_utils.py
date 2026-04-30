from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from commit_coach.git_utils import (
    GitError,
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


def test_get_staged_diff_wraps_git_failure_in_git_error(
    tmp_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A `git diff` non-zero exit must raise GitError, not CalledProcessError."""
    import subprocess as _sp

    real_run = _sp.run

    def fake_run(*args, **kwargs):  # type: ignore[no-untyped-def]
        cmd = args[0] if args else kwargs.get("args")
        if isinstance(cmd, list) and "diff" in cmd:
            return _sp.CompletedProcess(args=cmd, returncode=128, stdout="", stderr="fatal: bad")
        return real_run(*args, **kwargs)

    monkeypatch.setattr(_sp, "run", fake_run)
    with pytest.raises(GitError):
        get_staged_diff(cwd=tmp_repo)


def test_truncate_diff_at_exact_limit_not_truncated() -> None:
    diff = "x" * 10
    assert truncate_diff(diff, limit=10) == diff


def test_truncate_diff_zero_limit_raises() -> None:
    with pytest.raises(ValueError):
        truncate_diff("abc", limit=0)


def test_truncate_diff_negative_limit_raises() -> None:
    with pytest.raises(ValueError):
        truncate_diff("abc", limit=-5)


def test_error_class_hierarchy() -> None:
    assert issubclass(NotARepoError, GitError)
    assert issubclass(NoStagedChangesError, GitError)
