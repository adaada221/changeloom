"""Read commit history from a local git repository via subprocess.

Isolated here so the rest of the package stays pure and testable: tests feed
``(sha, message)`` pairs directly into the parser without touching git.
"""

from __future__ import annotations

import subprocess

# Unit separator between sha and subject; record separator between commits.
_UNIT = "\x1f"
_RECORD = "\x1e"


def read_commits(rev_range: str, repo_path: str = ".") -> list[tuple[str, str]]:
    """Return ``(sha, message)`` pairs for ``rev_range`` (e.g. ``v1.0..HEAD``).

    Uses ``%B`` so multi-line bodies (and BREAKING CHANGE footers) are captured.
    """

    fmt = f"%H{_UNIT}%B{_RECORD}"
    cmd = ["git", "-C", repo_path, "log", f"--format={fmt}", rev_range]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)

    pairs: list[tuple[str, str]] = []
    for record in result.stdout.split(_RECORD):
        record = record.strip()
        if not record:
            continue
        sha, _, message = record.partition(_UNIT)
        pairs.append((sha.strip(), message.strip()))
    return pairs
