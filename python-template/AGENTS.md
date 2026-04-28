# Coding-agent guidelines for {{ project_slug }}

This is a **codegen agent** that writes Python and runs it in a remote sandbox.

## Layout
- `src/{{ project_slug_underscore }}/agent.py` — `run(task)` runs the loop. The loop has three jobs: ask LLM, run sandbox, decide when to stop.
- `src/{{ project_slug_underscore }}/llm.py` — provider factory. `chat(messages) -> str`.
- `src/{{ project_slug_underscore }}/sandbox/__init__.py` — `get_sandbox()` factory.
- `src/{{ project_slug_underscore }}/sandbox/{e2b,modal}.py` — concrete backends. Each has the same `Sandbox` interface: `run_code(code) -> ExecResult` and `close()`.
- `src/{{ project_slug_underscore }}/cli.py` — Typer CLI.

## Conventions
- Sandbox backends speak a small interface — adding a new one is a new module + a branch in the factory.
- Code parsing: extract the FIRST python fenced block from the LLM reply. If the LLM doesn't fence it, ask again.
- Stop conditions: LLM emits a sentinel like `<DONE>` *or* step count >= `MAX_STEPS`.
- Never hardcode credentials. Read all config from `Settings` (loaded from `.env`).

## Testing
- Stub the sandbox to verify the loop terminates, parses code correctly, and respects `MAX_STEPS`.

## Quality gates
- `make lint` — Ruff
- `make typecheck` — ty
- `make test` — pytest
- pre-commit hooks run on every commit (installed by `make install`).
