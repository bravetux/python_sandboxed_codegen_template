"""LLM provider — single `chat(messages) -> str` interface used by the agent loop."""

from {{ project_slug_underscore }}.settings import get_settings


def chat(messages: list[dict]) -> str:
    """Return the assistant's text reply for the given OpenAI-style message list."""
    s = get_settings()
{% if llm_provider == "anthropic" %}
    from anthropic import Anthropic

    if not s.anthropic_api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is required")
    client = Anthropic(api_key=s.anthropic_api_key)
    sys_msgs = [m["content"] for m in messages if m["role"] == "system"]
    user_msgs = [m for m in messages if m["role"] != "system"]
    msg = client.messages.create(
        model=s.model_id,
        max_tokens=4096,
        system="\n\n".join(sys_msgs) if sys_msgs else "",
        messages=user_msgs,
    )
    return "".join(b.text for b in msg.content if b.type == "text")
{% elif llm_provider == "openai" %}
    from openai import OpenAI

    if not s.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is required")
    client = OpenAI(api_key=s.openai_api_key)
    resp = client.chat.completions.create(
        model=s.openai_model_id,
        max_tokens=4096,
        messages=messages,
    )
    return resp.choices[0].message.content or ""
{% endif %}
