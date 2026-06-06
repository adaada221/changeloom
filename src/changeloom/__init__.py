"""changeloom — conventional-commit history into clean, grouped release notes.

Parse a range of git commits, bucket them by conventional-commit type, and
optionally ask a small LLM to polish the section summaries. The parsing and
grouping are deterministic and pure; the model only rewrites prose.
"""

from __future__ import annotations

__version__ = "0.1.0"

from changeloom.core import build_changelog, group_commits, render_markdown
from changeloom.models import (
    Changelog,
    ChangelogSection,
    Commit,
    CommitType,
)
from changeloom.parser import parse_commit, parse_commits

__all__ = [
    "Changelog",
    "ChangelogSection",
    "Commit",
    "CommitType",
    "parse_commit",
    "parse_commits",
    "build_changelog",
    "group_commits",
    "render_markdown",
    "__version__",
]
