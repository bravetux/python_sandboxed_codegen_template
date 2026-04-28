"""Sandbox factory + shared interface."""

from dataclasses import dataclass
from typing import Protocol

from {{ project_slug_underscore }}.settings import get_settings


@dataclass(frozen=True)
class ExecResult:
    stdout: str
    stderr: str
    error: str | None = None  # exception text if execution raised


class Sandbox(Protocol):
    def run_code(self, code: str) -> ExecResult: ...
    def close(self) -> None: ...


def get_sandbox() -> Sandbox:
    provider = get_settings().sandbox_provider
    if provider == "e2b":
        from .e2b import E2BSandbox
        return E2BSandbox()
    if provider == "modal":
        from .modal import ModalSandbox
        return ModalSandbox()
    raise ValueError(f"Unknown sandbox_provider: {provider}")
