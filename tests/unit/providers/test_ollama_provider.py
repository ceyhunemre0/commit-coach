from __future__ import annotations

import httpx
import pytest
from pytest_mock import MockerFixture

from commit_coach.models import Config
from commit_coach.providers import ProviderError, get_provider
from commit_coach.providers.ollama_provider import OllamaProvider


def test_ollama_generate_returns_content(mocker: MockerFixture) -> None:
    cfg = Config()
    cfg.provider = "ollama"
    fake = httpx.Response(
        200,
        json={"message": {"content": '[{"type":"feat","scope":null,"subject":"x","body":null}]'}},
    )
    mocker.patch("httpx.Client.post", return_value=fake)
    out = OllamaProvider(cfg.ollama).generate("diff", n=3)
    assert "feat" in out


def test_ollama_connection_error_wraps(mocker: MockerFixture) -> None:
    cfg = Config()
    mocker.patch("httpx.Client.post", side_effect=httpx.ConnectError("refused"))
    with pytest.raises(ProviderError, match="not reachable"):
        OllamaProvider(cfg.ollama).generate("diff")


def test_ollama_non_200_wraps(mocker: MockerFixture) -> None:
    cfg = Config()
    fake = httpx.Response(500, text="server error")
    mocker.patch("httpx.Client.post", return_value=fake)
    with pytest.raises(ProviderError, match="500"):
        OllamaProvider(cfg.ollama).generate("diff")


def test_factory_returns_ollama_provider() -> None:
    cfg = Config()
    cfg.provider = "ollama"
    provider = get_provider(cfg)
    assert provider.name == "ollama"


def test_ollama_payload_shape(mocker: MockerFixture) -> None:
    cfg = Config()
    fake = httpx.Response(200, json={"message": {"content": "[]"}})
    post_mock = mocker.patch("httpx.Client.post", return_value=fake)

    OllamaProvider(cfg.ollama).generate("my-diff", n=4)

    call_args = post_mock.call_args
    url = call_args.args[0] if call_args.args else call_args.kwargs.get("url")
    assert url is not None
    assert url.endswith("/api/chat")
    payload = call_args.kwargs["json"]
    assert payload["model"] == cfg.ollama.model
    assert payload["stream"] is False
    assert payload["messages"][0]["role"] == "system"
    assert payload["messages"][1]["role"] == "user"
    assert "my-diff" in payload["messages"][1]["content"]
    assert payload["options"]["temperature"] == 0.4


def test_ollama_malformed_response_raises(mocker: MockerFixture) -> None:
    cfg = Config()
    fake = httpx.Response(200, json={"unexpected": "shape"})
    mocker.patch("httpx.Client.post", return_value=fake)
    with pytest.raises(ProviderError, match="Unexpected Ollama response shape"):
        OllamaProvider(cfg.ollama).generate("diff")


def test_ollama_non_string_content_raises(mocker: MockerFixture) -> None:
    cfg = Config()
    fake = httpx.Response(200, json={"message": {"content": None}})
    mocker.patch("httpx.Client.post", return_value=fake)
    with pytest.raises(ProviderError, match="content type"):
        OllamaProvider(cfg.ollama).generate("diff")


def test_ollama_generic_http_error_wraps(mocker: MockerFixture) -> None:
    """Non-connect HTTPError (e.g. ReadTimeout) should also wrap as ProviderError."""
    cfg = Config()
    mocker.patch("httpx.Client.post", side_effect=httpx.ReadTimeout("timeout"))
    with pytest.raises(ProviderError):
        OllamaProvider(cfg.ollama).generate("diff")
