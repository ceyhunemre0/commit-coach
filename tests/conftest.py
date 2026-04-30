from __future__ import annotations

import subprocess
from pathlib import Path

import pytest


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
