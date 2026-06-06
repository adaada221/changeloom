"""Shared fixtures — FakeClient lets the suite run offline in CI (no endpoint)."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from changeloom.client import ClientConfig, SummaryClient


class FakeClient(SummaryClient):
    """In-memory client returning canned responses; no HTTP."""

    def __init__(self, responder: Callable[[list[dict[str, str]]], str]):
        self.config = ClientConfig(
            api_key="test",
            base_url="http://test",
            model="fake",
            temperature=0.0,
            seed=7,
        )
        self._responder = responder

    def chat(self, messages: list[dict[str, str]], **overrides: object) -> str:  # type: ignore[override]
        return self._responder(messages)


@pytest.fixture
def fake_client() -> Callable[[str], FakeClient]:
    """Factory: pass the canned response string the fake should return."""

    def _factory(canned: str) -> FakeClient:
        return FakeClient(responder=lambda _msgs: canned)

    return _factory
