from commit_coach.prompt import SYSTEM_PROMPT, build_user_prompt


def test_system_prompt_mentions_conventional_commits() -> None:
    assert "Conventional Commits" in SYSTEM_PROMPT
    assert "JSON array" in SYSTEM_PROMPT


def test_build_user_prompt_includes_diff() -> None:
    diff = "diff --git a/foo b/foo"
    out = build_user_prompt(diff, n=3)
    assert diff in out
    assert "3 candidate" in out


def test_build_user_prompt_respects_n() -> None:
    out = build_user_prompt("d", n=5)
    assert "5 candidate" in out
