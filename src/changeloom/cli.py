"""Command-line interface for changeloom."""

from __future__ import annotations

import sys

import click
from rich.console import Console

from changeloom.core import build_changelog, render_markdown
from changeloom.gitlog import read_commits
from changeloom.parser import parse_commits

console = Console()


@click.group()
@click.version_option()
def main() -> None:
    """changeloom — turn commit history into clean, grouped release notes."""


@main.command()
@click.argument("rev_range", default="HEAD")
@click.option("--version", "version", default="Unreleased", help="Version heading for the notes.")
@click.option("--repo", default=".", help="Path to the git repository.")
@click.option("--summary/--no-summary", default=False, help="Add an LLM one-line summary.")
@click.option("-o", "--output", type=click.Path(), default=None, help="Write to file instead of stdout.")
def generate(rev_range: str, version: str, repo: str, summary: bool, output: str | None) -> None:
    """Generate release notes for a commit range (default: HEAD).

    Example: changeloom generate v1.0.0..HEAD --version 1.1.0
    """

    try:
        raw = read_commits(rev_range, repo)
    except Exception as exc:  # noqa: BLE001 - surface git errors cleanly
        console.print(f"[red]Failed to read git history:[/] {exc}")
        sys.exit(1)

    commits = parse_commits(raw)
    changelog = build_changelog(version, commits)
    markdown = render_markdown(changelog)

    if summary:
        markdown = _prepend_summary(markdown)

    if output:
        with open(output, "w", encoding="utf-8") as fh:
            fh.write(markdown)
        console.print(f"[green]Wrote[/] {output} ({len(commits)} commits)")
    else:
        click.echo(markdown)


def _prepend_summary(markdown: str) -> str:
    """Ask the configured model for a one-line summary; degrade gracefully."""

    from changeloom.client import SummaryClient
    from changeloom.prompts import build_summary_messages

    try:
        client = SummaryClient()
        sentence = client.chat(build_summary_messages(markdown)).strip()
    except Exception as exc:  # noqa: BLE001 - summary is best-effort
        console.print(f"[yellow]Summary skipped:[/] {exc}", highlight=False)
        return markdown

    if not sentence:
        return markdown

    lines = markdown.splitlines()
    # Insert the summary right after the "## version" heading.
    if lines and lines[0].startswith("## "):
        return "\n".join([lines[0], "", f"> {sentence}", *lines[1:]]) + "\n"
    return f"> {sentence}\n\n{markdown}"


if __name__ == "__main__":
    main()
