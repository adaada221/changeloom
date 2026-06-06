"""Core grouping + rendering — pure, deterministic, no I/O and no LLM."""

from __future__ import annotations

from changeloom.models import (
    SECTION_ORDER,
    Changelog,
    ChangelogSection,
    Commit,
)


def group_commits(commits: list[Commit]) -> list[ChangelogSection]:
    """Bucket commits by type, preserving SECTION_ORDER. Empty types dropped."""

    buckets: dict = {t: [] for t in SECTION_ORDER}
    for commit in commits:
        buckets[commit.type].append(commit)

    return [
        ChangelogSection(type=t, commits=buckets[t])
        for t in SECTION_ORDER
        if buckets[t]
    ]


def build_changelog(version: str, commits: list[Commit]) -> Changelog:
    """Assemble a Changelog from parsed commits."""

    sections = group_commits(commits)
    breaking = [c for c in commits if c.breaking]
    return Changelog(version=version, sections=sections, breaking_changes=breaking)


def _format_line(commit: Commit) -> str:
    scope = f"**{commit.scope}:** " if commit.scope else ""
    return f"- {scope}{commit.summary} ({commit.short_sha})"


def render_markdown(changelog: Changelog) -> str:
    """Render a Changelog to Keep-a-Changelog-style markdown."""

    lines: list[str] = [f"## {changelog.version}", ""]

    if changelog.breaking_changes:
        lines.append("### ⚠ BREAKING CHANGES")
        lines.append("")
        for commit in changelog.breaking_changes:
            lines.append(_format_line(commit))
        lines.append("")

    for section in changelog.sections:
        lines.append(f"### {section.heading}")
        lines.append("")
        for commit in section.commits:
            lines.append(_format_line(commit))
        lines.append("")

    if changelog.is_empty:
        lines.append("_No notable changes._")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
