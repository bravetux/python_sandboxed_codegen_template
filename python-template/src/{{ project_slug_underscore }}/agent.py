"""The codegen agent loop: ask LLM → exec in sandbox → feed result back → repeat."""

import re
from collections.abc import Callable
from dataclasses import dataclass

from {{ project_slug_underscore }}.llm import chat
from {{ project_slug_underscore }}.sandbox import ExecResult, Sandbox, get_sandbox
from {{ project_slug_underscore }}.settings import get_settings


SYSTEM_PROMPT = (
    "You are a Python coding agent. To answer the user's task, write Python in a "
    "fenced code block (```python ... ```). The code will be executed in a sandbox "
    "and the output returned to you. Iterate until you have the final answer, then "
    "reply with FINAL: <answer> on its own line and stop emitting code."
)

CODE_FENCE = re.compile(r"```python\s*\n(.*?)```", re.DOTALL)
FINAL_ANSWER = re.compile(r"^FINAL:\s*(.+)$", re.MULTILINE)


@dataclass(frozen=True)
class StepRecord:
    code: str | None
    result: ExecResult | None
    reply: str


@dataclass(frozen=True)
class AgentResult:
    answer: str
    steps: list[StepRecord]


def run(
    task: str,
    *,
    sandbox: Sandbox | None = None,
    chat_fn: Callable[[list[dict]], str] | None = None,
) -> AgentResult:
    s = get_settings()
    chat_fn = chat_fn or chat
    sandbox = sandbox or get_sandbox()
    messages: list[dict] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task},
    ]
    steps: list[StepRecord] = []

    try:
        for _ in range(s.max_steps):
            reply = chat_fn(messages)
            messages.append({"role": "assistant", "content": reply})

            if (final := FINAL_ANSWER.search(reply)):
                steps.append(StepRecord(code=None, result=None, reply=reply))
                return AgentResult(answer=final.group(1).strip(), steps=steps)

            match = CODE_FENCE.search(reply)
            if not match:
                # No code, no FINAL: nudge the model.
                steps.append(StepRecord(code=None, result=None, reply=reply))
                messages.append({
                    "role": "user",
                    "content": "Reply with either a ```python``` code block or `FINAL: <answer>`.",
                })
                continue

            code = match.group(1)
            result = sandbox.run_code(code)
            steps.append(StepRecord(code=code, result=result, reply=reply))

            feedback = _format_result(result)
            messages.append({"role": "user", "content": feedback})

        return AgentResult(
            answer="(no FINAL emitted; max_steps reached)",
            steps=steps,
        )
    finally:
        try:
            sandbox.close()
        except Exception:  # noqa: BLE001
            pass


def _format_result(r: ExecResult) -> str:
    parts = []
    if r.stdout.strip():
        parts.append(f"stdout:\n{r.stdout.strip()}")
    if r.stderr.strip():
        parts.append(f"stderr:\n{r.stderr.strip()}")
    if r.error:
        parts.append(f"error:\n{r.error.strip()}")
    return "\n\n".join(parts) or "(no output)"
