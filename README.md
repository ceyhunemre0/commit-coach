# commit-coach

AI-powered conventional commit message suggestions for staged git changes.

## Install (development)

```bash
git clone <repo-url>
cd commit-coach
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Configure

OpenAI:

```bash
commit-coach config set provider openai
commit-coach config set openai.api_key sk-...
```

Or via env vars:

```bash
export COMMIT_COACH_OPENAI_API_KEY=sk-...
```

Ollama (local):

```bash
commit-coach config set provider ollama
commit-coach config set ollama.model llama3.1
ollama serve &
```

## Usage

```bash
git add .
commit-coach suggest
```

Output:

```
1. feat(cli): add suggest command

   adds the suggest command for v0.1

2. feat: add conventional commit coach

3. chore: bootstrap project structure
```

## Commands

- `commit-coach suggest [--n N] [--cwd PATH] [--provider P]` — generate suggestions
- `commit-coach config get <key>` — read a config value
- `commit-coach config set <key> <value>` — write a config value
- `commit-coach config show` — print full config as JSON
- `commit-coach --version` — print version

## Exit Codes

- 0: success
- 1: no staged changes
- 2: not inside a git repository
- 3: configuration error (corrupt config file or invalid value)
- 5: provider error (network, API failure, missing API key)
- 6: parser error (LLM returned malformed output)

## Configuration Reference

`~/.commit-coach/config.toml`:

```toml
provider = "openai"

[openai]
api_key = ""
model = "gpt-4o-mini"
base_url = "https://api.openai.com/v1"

[ollama]
base_url = "http://localhost:11434"
model = "llama3.1"
```

Environment overrides:

- `COMMIT_COACH_PROVIDER` — `openai`, `ollama`, or `anthropic`
- `COMMIT_COACH_OPENAI_API_KEY` / `COMMIT_COACH_OPENAI_MODEL`
- `COMMIT_COACH_OLLAMA_BASE_URL` / `COMMIT_COACH_OLLAMA_MODEL`
- `COMMIT_COACH_ANTHROPIC_API_KEY`
- `COMMIT_COACH_CONFIG_DIR` — alternate config directory (used in tests)

## Development

```bash
.venv/bin/pytest                # tests + coverage gate (80%)
.venv/bin/ruff check .          # lint
.venv/bin/ruff format --check . # format check
.venv/bin/mypy commit_coach     # type check
pre-commit install              # enable git hooks
```

## License

MIT
