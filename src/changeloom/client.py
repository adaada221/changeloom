"""OpenAI-compatible client wrapper for the optional summary-polish step.

Defaults to a small, cheap model — the task is light prose cleanup, not heavy
reasoning. Configuration comes from ``CHANGELOOM_*`` environment variables so
the same code runs in CI (against a fake) and in production.
"""

from __future__ import annotations

import os

from openai import OpenAI
from pydantic import BaseModel, Field


class ClientConfig(BaseModel):
    """Connection + sampling configuration."""

    api_key: str = Field(default="EMPTY")
    base_url: str = Field(default="https://api.openai.com/v1")
    model: str = Field(default="gpt-4o-mini")
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    seed: int = Field(default=7)
    max_tokens: int = Field(default=512, gt=0)

    @classmethod
    def from_env(cls) -> ClientConfig:
        return cls(
            api_key=os.environ.get("CHANGELOOM_API_KEY", "EMPTY"),
            base_url=os.environ.get("CHANGELOOM_BASE_URL", "https://api.openai.com/v1"),
            model=os.environ.get("CHANGELOOM_MODEL", "gpt-4o-mini"),
        )


class SummaryClient:
    """Thin, deterministic wrapper around the chat-completions endpoint."""

    def __init__(self, config: ClientConfig | None = None):
        self.config = config or ClientConfig.from_env()
        self._client = OpenAI(api_key=self.config.api_key, base_url=self.config.base_url)

    def chat(self, messages: list[dict[str, str]], **overrides: object) -> str:
        params: dict[str, object] = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "seed": self.config.seed,
            "max_tokens": self.config.max_tokens,
        }
        params.update(overrides)
        response = self._client.chat.completions.create(**params)  # type: ignore[arg-type]
        return response.choices[0].message.content or ""
