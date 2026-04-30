from __future__ import annotations

import subprocess
from pathlib import Path


class GitError(Exception):
    pass


class NotARepoError(GitError):
    pass


class NoStagedChangesError(GitError):
    pass


TRUNCATE_MARKER = "\n\n[diff truncated]"


def is_git_repo(cwd: Path) -> bool:
    result = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return result.returncode == 0 and result.stdout.strip() == "true"


def get_staged_diff(cwd: Path) -> str:
    if not is_git_repo(cwd):
        raise NotARepoError(f"Not a git repository: {cwd}")
    result = subprocess.run(
        ["git", "diff", "--cached", "--no-color"],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise GitError(f"git diff failed: {result.stderr.strip()}")
    diff = result.stdout
    if not diff.strip():
        raise NoStagedChangesError("No staged changes.")
    return diff


def truncate_diff(diff: str, limit: int = 8000) -> str:
    if limit <= 0:
        raise ValueError("limit must be positive")
    if len(diff) <= limit:
        return diff
    return diff[:limit] + TRUNCATE_MARKER
