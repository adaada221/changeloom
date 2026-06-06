"""Pydantic schemas — the data contract for commits and rendered changelogs."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class CommitType(StrEnum):
    """Conventional-commit types, plus a catch-all."""

    FEAT = "feat"
    FIX = "fix"
    PERF = "perf"
    REFACTOR = "refactor"
    DOCS = "docs"
    TEST = "test"
    BUILD = "build"
    CI = "ci"
    CHORE = "chore"
    STYLE = "style"
    REVERT = "revert"
    OTHER = "other"

    @property
    def heading(self) -> str:
        """Human-facing section heading for this type."""
        return {
            CommitType.FEAT: "Features",
            CommitType.FIX: "Bug Fixes",
            CommitType.PERF: "Performance",
            CommitType.REFACTOR: "Refactoring",
            CommitType.DOCS: "Documentation",
            CommitType.TEST: "Tests",
            CommitType.BUILD: "Build System",
            CommitType.CI: "Continuous Integration",
            CommitType.CHORE: "Chores",
            CommitType.STYLE: "Styling",
            CommitType.REVERT: "Reverts",
            CommitType.OTHER: "Other Changes",
        }[self]


# The order sections appear in a rendered changelog.
SECTION_ORDER: list[CommitType] = [
    CommitType.FEAT,
    CommitType.FIX,
    CommitType.PERF,
    CommitType.REFACTOR,
    CommitType.DOCS,
    CommitType.TEST,
    CommitType.BUILD,
    CommitType.CI,
    CommitType.CHORE,
    CommitType.STYLE,
    CommitType.REVERT,
    CommitType.OTHER,
]


class Commit(BaseModel):
    """A single parsed commit."""

    sha: str = Field(..., min_length=4)
    type: CommitType = CommitType.OTHER
    scope: str | None = None
    summary: str = Field(..., min_length=1)
    breaking: bool = False

    @property
    def short_sha(self) -> str:
        return self.sha[:7]


class ChangelogSection(BaseModel):
    """A group of commits sharing one type."""

    type: CommitType
    commits: list[Commit] = Field(default_factory=list)

    @property
    def heading(self) -> str:
        return self.type.heading


class Changelog(BaseModel):
    """A full rendered changelog for one version."""

    version: str
    sections: list[ChangelogSection] = Field(default_factory=list)
    breaking_changes: list[Commit] = Field(default_factory=list)

    @property
    def is_empty(self) -> bool:
        return not any(section.commits for section in self.sections)
