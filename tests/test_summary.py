"""Tests for the optional summary step, using the offline FakeClient."""

from __future__ import annotations

from collections.abc import Callable

from changeloom.prompts import SYSTEM_PROMPT, build_summary_messages


def test_summary_messages_shape():
    msgs = build_summary_messages("## 1.0.0\n\n### Features\n- a")
    assert msgs[0]["role"] == "system"
    assert msgs[0]["content"] == SYSTEM_PROMPT
    assert msgs[1]["role"] == "user"
    assert "Features" in msgs[1]["content"]


def test_fake_client_returns_canned(fake_client: Callable[[str], object]):
    canned = "This release adds dark mode and fixes login crashes."
    client = fake_client(canned)
    out = client.chat(build_summary_messages("## 1.0.0"))  # type: ignore[attr-defined]
    assert out == canned
