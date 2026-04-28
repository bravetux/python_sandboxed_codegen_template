"""E2B Code Interpreter sandbox."""

from {{ project_slug_underscore }}.settings import get_settings


class E2BSandbox:
    def __init__(self) -> None:
        from e2b_code_interpreter import Sandbox

        s = get_settings()
        if not s.e2b_api_key:
            raise RuntimeError("E2B_API_KEY is required for sandbox_provider=e2b")
        self._sb = Sandbox(api_key=s.e2b_api_key)

    def run_code(self, code: str):
        from {{ project_slug_underscore }}.sandbox import ExecResult

        execution = self._sb.run_code(code)
        return ExecResult(
            stdout="".join(execution.logs.stdout),
            stderr="".join(execution.logs.stderr),
            error=str(execution.error) if execution.error else None,
        )

    def close(self) -> None:
        self._sb.kill()
