"""Prompt templates for the optional one-line release summary.

The model writes a single human-friendly sentence describing the release as a
whole. It never invents entries — it summarizes the structured changelog it is
given. The actual section content always comes from the deterministic core.
"""

from __future__ import annotations

SYSTEM_PROMPT = (
    "You are a release-notes editor. Given a structured changelog in markdown, "
    "write a single friendly sentence (max 25 words) summarizing the release "
    "for end users. Mention the most user-visible theme. Do not list every "
    "item, do not invent changes, and do not output anything except the sentence."
)


def build_summary_messages(changelog_markdown: str) -> list[dict[str, str]]:
    """Build the chat messages asking for a one-line release summary."""

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Here is the changelog:\n\n{changelog_markdown}",
        },
    ]
