# {{ project_slug }}

> {{ project_description }}

LLM = `{{ llm_provider }}`. Sandbox = `{{ sandbox_provider }}`.

## Quick start

```bash
cp .env.example .env
make install
make run task="Compute the sum of squares of the first 1000 integers"
```

## How the loop works

1. The agent asks the LLM for Python that solves the task.
2. Code is parsed from markdown fences in the reply.
3. The sandbox runs the code; stdout / stderr / final value come back.
4. The agent feeds output to the LLM and repeats until the LLM says done or `MAX_STEPS` is hit.

## What's inside

- `src/{{ project_slug_underscore }}/agent.py` — the loop.
- `src/{{ project_slug_underscore }}/llm.py` — provider factory.
- `src/{{ project_slug_underscore }}/sandbox/` — factory + backend modules (`e2b.py`, `modal.py`).
- `src/{{ project_slug_underscore }}/cli.py` — Typer CLI.

## Switching the sandbox

Re-run copier:

```bash
uvx copier update --defaults --data sandbox_provider=modal
```

## Testing

```bash
make test
make lint
make typecheck
```
