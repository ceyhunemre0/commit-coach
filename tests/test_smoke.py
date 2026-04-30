import commit_coach


def test_version_exists() -> None:
    assert commit_coach.__version__ == "0.1.0"
