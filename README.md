# Python Sandboxed Codegen Template (`python_sandboxed_codegen_template`)

A Copier template for an LLM agent that **writes Python code, executes it in a remote sandbox, and feeds the output back into the loop**. Pick the sandbox provider at scaffold time: [E2B](https://e2b.dev/) (purpose-built for AI code-exec) or [Modal](https://modal.com/) (general compute platform with a sandbox API).

## Why this template
- **Code-as-tools agent loop** — the LLM emits Python, the sandbox runs it, the agent sees the output. Solves "do real math / data work" tasks that pure-text agents can't.
- **Sandbox-agnostic** — same factory shape as the RAG template; swap E2B ↔ Modal without changing the agent loop.
- **Provider-agnostic LLM** — Anthropic or OpenAI.
- **Bounded by step + token budgets** to prevent runaway loops.

## Technology stack
- Sandbox: [E2B](https://github.com/e2b-dev/E2B) or [Modal](https://github.com/modal-labs/modal-client).
- LLM: `anthropic` or `openai`.
- [pydantic-settings](https://docs.pydantic.dev/), [Typer](https://typer.tiangolo.com/), [Copier](https://copier.readthedocs.io/), [uv](https://docs.astral.sh/uv/), [ruff](https://docs.astral.sh/ruff/), `pre-commit`, `pytest`.

## Usage

```bash
uvx copier copy Template/python_sandboxed_codegen_template my_codegen \
  --data package_name=my_codegen \
  --data project_description="My codegen agent" \
  --data github_username=YOU \
  --data sandbox_provider=e2b
```

## Quick start

```bash
cd my_codegen
cp .env.example .env       # add ANTHROPIC_API_KEY + E2B_API_KEY
make install
make run task="Compute the sum of squares of the first 1000 integers"
```

## Generated project structure

```
your-project/
├── pyproject.toml
├── Makefile
├── .env.example
├── AGENTS.md
├── src/<package>/
│   ├── settings.py
│   ├── llm.py              # provider factory
│   ├── agent.py            # the loop: ask LLM → exec → feed result back
│   ├── cli.py              # typer: run, list-providers
│   └── sandbox/
│       ├── __init__.py     # get_sandbox() factory
│       ├── e2b.py
│       └── modal.py
├── tests/
├── docker/
└── scripts/
```

## How the loop works

1. The agent asks the LLM for a Python snippet that solves the task.
2. The snippet is parsed out of the reply (markdown code fences).
3. The sandbox runs the snippet and returns stdout / stderr / value.
4. The agent feeds the output back to the LLM.
5. Repeat until the LLM declares done or `MAX_STEPS` is reached.

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | (chosen at scaffold) | `anthropic` or `openai` |
| `ANTHROPIC_API_KEY` | | Required when Anthropic |
| `OPENAI_API_KEY` | | Required when OpenAI |
| `MODEL_ID` | `claude-sonnet-4-6` | Anthropic model |
| `OPENAI_MODEL_ID` | `gpt-4o` | OpenAI model |
| `SANDBOX_PROVIDER` | (chosen at scaffold) | `e2b` or `modal` |
| `E2B_API_KEY` | | Required when `sandbox_provider=e2b` |
| `MODAL_TOKEN_ID` / `MODAL_TOKEN_SECRET` | | Required when `sandbox_provider=modal` |
| `MAX_STEPS` | `8` | Maximum LLM↔sandbox round-trips per task |
| `LOG_LEVEL` | `INFO` | |

## Update an existing project

```bash
uvx copier update --defaults
```
