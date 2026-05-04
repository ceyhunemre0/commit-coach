from __future__ import annotations

import json as _json
import sys
from pathlib import Path

import click
from dotenv import load_dotenv
from pydantic import ValidationError

from commit_coach import __version__
from commit_coach.config import ConfigError, load_config, save_config, set_value
from commit_coach.git_utils import (
    NoStagedChangesError,
    NotARepoError,
    get_staged_diff,
    truncate_diff,
)
from commit_coach.parser import ParseError, parse_response
from commit_coach.providers import ProviderError, get_provider


@click.group()
@click.version_option(__version__, prog_name="commit-coach")
def main() -> None:
    """commit-coach: AI-powered conventional commit suggestions."""
    load_dotenv(dotenv_path=Path.cwd() / ".env", override=False)


@main.command()
@click.option("--n", type=int, default=3, help="Number of candidates.")
@click.option(
    "--cwd",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Repository path (defaults to current directory).",
)
@click.option(
    "--provider",
    type=click.Choice(["openai", "ollama", "anthropic"]),
    default=None,
    help="Override configured provider.",
)
@click.option(
    "--json",
    "as_json",
    is_flag=True,
    default=False,
    help="Emit suggestions as a JSON array instead of numbered text.",
)
def suggest(n: int, cwd: Path | None, provider: str | None, as_json: bool) -> None:
    """Generate conventional commit message suggestions for staged changes."""
    repo = cwd or Path.cwd()

    try:
        cfg = load_config()
    except ConfigError as e:
        click.echo(f"Config error: {e}", err=True)
        sys.exit(3)

    if provider:
        try:
            cfg.provider = provider  # type: ignore[assignment]
        except ValidationError as e:
            click.echo(f"Config error: {e}", err=True)
            sys.exit(3)

    try:
        diff = get_staged_diff(cwd=repo)
    except NotARepoError as e:
        click.echo(f"Not inside a git repository: {e}", err=True)
        sys.exit(2)
    except NoStagedChangesError:
        click.echo("No staged changes. Run `git add` first.", err=True)
        sys.exit(1)

    diff = truncate_diff(diff)

    try:
        provider_impl = get_provider(cfg)
        raw = provider_impl.generate(diff, n=n)
    except ProviderError as e:
        click.echo(f"Provider error: {e}", err=True)
        sys.exit(5)

    try:
        suggestions = parse_response(raw)
    except ParseError as e:
        click.echo(f"LLM returned malformed output: {e}", err=True)
        click.echo(raw, err=True)
        sys.exit(6)

    if not suggestions:
        click.echo("No valid suggestions returned. Raw response:", err=True)
        click.echo(raw, err=True)
        sys.exit(6)

    if as_json:
        payload = [{**s.model_dump(), "message": s.format()} for s in suggestions]
        click.echo(_json.dumps(payload, indent=2))
        return

    for i, s in enumerate(suggestions, 1):
        click.echo(f"{i}. {s.format()}")
        click.echo()


@main.group()
def config() -> None:
    """Manage commit-coach configuration."""


@config.command("get")
@click.argument("key")
def config_get(key: str) -> None:
    cfg = load_config()
    parts = key.split(".")
    target: object = cfg
    try:
        for part in parts:
            target = getattr(target, part)
    except AttributeError:
        click.echo(f"Unknown key: {key}", err=True)
        sys.exit(3)
    click.echo(target if target is not None else "")


@config.command("set")
@click.argument("key")
@click.argument("value")
def config_set(key: str, value: str) -> None:
    cfg = load_config()
    try:
        set_value(cfg, key, value)
    except KeyError:
        click.echo(f"Unknown key: {key}", err=True)
        sys.exit(3)
    except ValidationError as e:
        click.echo(f"Invalid value for {key}: {e}", err=True)
        sys.exit(3)
    save_config(cfg)
    click.echo(f"Set {key}={value}")


@config.command("show")
def config_show() -> None:
    cfg = load_config()
    click.echo(_json.dumps(cfg.model_dump(), indent=2))
