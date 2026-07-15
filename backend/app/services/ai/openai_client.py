"""Thin wrapper around the OpenAI Chat Completions API."""
from __future__ import annotations

from typing import Any

from openai import OpenAI

from app.core.config import settings
from app.core.errors import OpenAINotConfiguredError, OpenAIRequestError


def get_client() -> OpenAI:
    if not settings.openai_api_key:
        raise OpenAINotConfiguredError(
            "OPENAI_API_KEY가 설정되지 않았습니다. backend/.env 에 키를 추가하세요."
        )
    return OpenAI(api_key=settings.openai_api_key)


def chat_completion(
    *,
    system: str,
    user: str,
    history: list[dict[str, str]] | None = None,
    temperature: float = 0.3,
) -> str:
    """Run a chat completion and return the assistant message text."""
    client = get_client()
    messages: list[dict[str, Any]] = [{"role": "system", "content": system}]
    if history:
        for turn in history:
            role = turn.get("role")
            content = turn.get("content")
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": user})

    try:
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            temperature=temperature,
        )
    except OpenAINotConfiguredError:
        raise
    except Exception as exc:  # noqa: BLE001 — surface any SDK/network error as 502
        raise OpenAIRequestError(f"OpenAI 요청 실패: {exc}") from exc

    choice = response.choices[0].message.content if response.choices else None
    if not choice:
        raise OpenAIRequestError("OpenAI 응답이 비어 있습니다.")
    return choice.strip()
