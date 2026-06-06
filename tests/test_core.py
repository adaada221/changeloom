"""Tests for grouping + markdown rendering."""

from __future__ import annotations

from changeloom.core import build_changelog, group_commits, render_markdown
from changeloom.models import CommitType
from changeloom.parser import parse_commits


def _sample_commits():
    return parse_commits(
        [
            ("aaa1111", "feat(ui): dark mode"),
            ("bbb2222", "feat: export to CSV"),
            ("ccc3333", "fix(api): null pointer on login"),
            ("ddd4444", "docs: update README"),
            ("eee5555", "chore: bump deps"),
        ]
    )


def test_group_orders_sections_and_drops_empty():
    sections = group_commits(_sample_commits())
    types = [s.type for s in sections]
    # feat before fix before docs before chore; no empty types like perf/test.
    assert types == [CommitType.FEAT, CommitType.FIX, CommitType.DOCS, CommitType.CHORE]
    assert CommitType.PERF not in types


def test_feat_section_keeps_both_commits():
    sections = group_commits(_sample_commits())
    feat = next(s for s in sections if s.type is CommitType.FEAT)
    assert len(feat.commits) == 2


def test_build_changelog_collects_breaking():
    commits = parse_commits(
        [
            ("aaa1111", "feat!: new pricing engine"),
            ("bbb2222", "fix: typo"),
        ]
    )
    cl = build_changelog("2.0.0", commits)
    assert cl.version == "2.0.0"
    assert len(cl.breaking_changes) == 1
    assert cl.is_empty is False


def test_render_markdown_structure():
    cl = build_changelog("1.1.0", _sample_commits())
    md = render_markdown(cl)
    assert md.startswith("## 1.1.0")
    assert "### Features" in md
    assert "### Bug Fixes" in md
    assert "**ui:** dark mode (aaa1111)" in md
    assert "**api:** null pointer on login (ccc3333)" in md


def test_render_breaking_section_first():
    commits = parse_commits([("aaa1111", "feat!: big change")])
    md = render_markdown(build_changelog("3.0.0", commits))
    assert "### ⚠ BREAKING CHANGES" in md
    assert md.index("BREAKING CHANGES") < md.index("### Features")


def test_empty_changelog_message():
    md = render_markdown(build_changelog("0.0.1", []))
    assert "_No notable changes._" in md
