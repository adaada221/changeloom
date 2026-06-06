"""Deterministic conventional-commit parser.

Recognizes the `type(scope)!: summary` grammar from the Conventional Commits
spec. Anything that doesn't match is bucketed as ``CommitType.OTHER`` so no
commit is ever dropped.
"""

from __future__ import annotations

import re

from changeloom.models import Commit, CommitType

# type(scope)!: summary  — scope and the breaking-"!" are optional.
_HEADER_RE = re.compile(
    r"^(?P<type>[a-zA-Z]+)"
    r"(?:\((?P<scope>[^)]+)\))?"
    r"(?P<breaking>!)?"
    r":\s*(?P<summary>.+)$"
)

_VALID_TYPES = {t.value for t in CommitType}


def parse_commit(sha: str, message: str) -> Commit:
    """Parse one commit's first line into a Commit.

    A trailing ``BREAKING CHANGE:`` footer anywhere in the message also flags
    the commit as breaking, matching the Conventional Commits spec.
    """

    first_line = message.strip().splitlines()[0] if message.strip() else ""
    footer_breaking = "BREAKING CHANGE" in message

    match = _HEADER_RE.match(first_line)
    raw_type = match.group("type").lower() if match else ""

    # Treat both "no match" and "unknown type" as a non-conventional commit:
    # keep the full first line so nothing is silently rewritten.
    if not match or raw_type not in _VALID_TYPES:
        return Commit(
            sha=sha,
            type=CommitType.OTHER,
            scope=None,
            summary=first_line or "(no message)",
            breaking=footer_breaking,
        )

    return Commit(
        sha=sha,
        type=CommitType(raw_type),
        scope=match.group("scope"),
        summary=match.group("summary").strip(),
        breaking=bool(match.group("breaking")) or footer_breaking,
    )


def parse_commits(raw: list[tuple[str, str]]) -> list[Commit]:
    """Parse a list of ``(sha, message)`` pairs into Commits."""

    return [parse_commit(sha, message) for sha, message in raw]
