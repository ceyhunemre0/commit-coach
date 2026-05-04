from __future__ import annotations

import os
import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def _isolate_commit_coach_env() -> Iterator[None]:
    saved = {k: v for k, v in os.environ.items() if k.startswith("COMMIT_COACH_")}
    for k in list(os.environ):
        if k.startswith("COMMIT_COACH_"):
            del os.environ[k]
    try:
        yield
    finally:
        for k in list(os.environ):
            if k.startswith("COMMIT_COACH_"):
                del os.environ[k]
        os.environ.update(saved)


@pytest.fixture(autouse=True)
def _isolate_cwd(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Chdir every test into its tmp_path so the CLI never picks up the project's .env."""
    monkeypatch.chdir(tmp_path)


@pytest.fixture
def tmp_repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-b", "main"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "Test"], cwd=tmp_path, check=True, capture_output=True
    )
    return tmp_path


@pytest.fixture
def sample_diff() -> str:
    return """diff --git a/foo.py b/foo.py
new file mode 100644
index 0000000..e69de29
--- /dev/null
+++ b/foo.py
@@ -0,0 +1,3 @@
+def hello():
+    return "world"
+
"""
