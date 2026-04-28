"""Settings load with build-time defaults."""

from {{ project_slug_underscore }}.settings import Settings, get_settings


def test_defaults() -> None:
    s = Settings()
    assert s.llm_provider in {"anthropic", "openai"}
    assert s.sandbox_provider in {"e2b", "modal"}
    assert s.max_steps > 0


def test_get_settings_is_cached() -> None:
    a = get_settings()
    b = get_settings()
    assert a is b
