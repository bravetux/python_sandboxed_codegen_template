"""Agent loop terminates correctly with stub LLM and sandbox."""

from {{ project_slug_underscore }}.agent import run
from {{ project_slug_underscore }}.sandbox import ExecResult


class FakeSandbox:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def run_code(self, code: str) -> ExecResult:
        self.calls.append(code)
        return ExecResult(stdout="42", stderr="", error=None)

    def close(self) -> None:
        pass


def test_agent_finishes_when_llm_emits_final() -> None:
    replies = iter([
        "Let me compute that.\n```python\nprint(42)\n```",
        "FINAL: 42",
    ])
    result = run(
        "What is the answer?",
        sandbox=FakeSandbox(),
        chat_fn=lambda _msgs: next(replies),
    )
    assert result.answer == "42"
    assert len(result.steps) == 2


def test_agent_runs_code_and_feeds_result_back() -> None:
    sb = FakeSandbox()
    replies = iter([
        "```python\nprint(2+2)\n```",
        "FINAL: 4",
    ])
    result = run(
        "What is 2+2?",
        sandbox=sb,
        chat_fn=lambda _msgs: next(replies),
    )
    assert sb.calls == ["print(2+2)\n"]
    assert result.answer == "4"


def test_agent_stops_at_max_steps_without_final(monkeypatch) -> None:
    # Set MAX_STEPS to 2 via env.
    monkeypatch.setenv("MAX_STEPS", "2")
    from {{ project_slug_underscore }}.settings import get_settings
    get_settings.cache_clear()

    sb = FakeSandbox()
    result = run(
        "irrelevant",
        sandbox=sb,
        chat_fn=lambda _msgs: "```python\nprint('keep going')\n```",
    )
    assert "no FINAL" in result.answer
    assert len(result.steps) == 2
