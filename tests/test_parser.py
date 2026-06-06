"""Tests for the conventional-commit parser."""

from __future__ import annotations

from changeloom.models import CommitType
from changeloom.parser import parse_commit, parse_commits


def test_parses_feat_with_scope():
    c = parse_commit("abc1234def", "feat(api): add pagination to /users")
    assert c.type is CommitType.FEAT
    assert c.scope == "api"
    assert c.summary == "add pagination to /users"
    assert c.breaking is False
    assert c.short_sha == "abc1234"


def test_parses_fix_without_scope():
    c = parse_commit("deadbeef00", "fix: handle empty response body")
    assert c.type is CommitType.FIX
    assert c.scope is None
    assert c.summary == "handle empty response body"


def test_bang_marks_breaking():
    c = parse_commit("1111aaaa", "feat(auth)!: drop legacy token format")
    assert c.type is CommitType.FEAT
    assert c.breaking is True


def test_footer_marks_breaking():
    msg = "refactor: rework config loader\n\nBREAKING CHANGE: config keys renamed"
    c = parse_commit("2222bbbb", msg)
    assert c.type is CommitType.REFACTOR
    assert c.breaking is True


def test_unknown_type_becomes_other():
    c = parse_commit("3333cccc", "wibble: something odd")
    assert c.type is CommitType.OTHER
    assert c.summary == "wibble: something odd"


def test_non_conventional_message_becomes_other():
    c = parse_commit("4444dddd", "just fixed some stuff")
    assert c.type is CommitType.OTHER
    assert c.summary == "just fixed some stuff"


def test_empty_message_is_safe():
    c = parse_commit("5555eeee", "")
    assert c.type is CommitType.OTHER
    assert c.summary == "(no message)"


def test_parse_commits_batch():
    raw = [
        ("aaa1111", "feat: a"),
        ("bbb2222", "fix: b"),
    ]
    commits = parse_commits(raw)
    assert [c.type for c in commits] == [CommitType.FEAT, CommitType.FIX]
