#!/usr/bin/env python3
"""Generate a categorized Markdown changelog from the current Git history."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
from pathlib import Path


CATEGORIES = ("Added", "Fixed", "Changed", "Removed")
TYPE_TO_CATEGORY = {
    "add": "Added",
    "feat": "Added",
    "feature": "Added",
    "fix": "Fixed",
    "bug": "Fixed",
    "change": "Changed",
    "chore": "Changed",
    "ci": "Changed",
    "docs": "Changed",
    "doc": "Changed",
    "perf": "Changed",
    "refactor": "Changed",
    "test": "Changed",
    "build": "Changed",
    "remove": "Removed",
    "removed": "Removed",
    "revert": "Removed",
}
CONVENTIONAL_TYPE = re.compile(r"^(?P<kind>[A-Za-z]+)(?:\([^)]*\))?(?:!)?:\s*(?P<summary>.+)$")


def run_git(*args: str) -> str:
    try:
        return subprocess.check_output(
            ["git", *args], stderr=subprocess.STDOUT, text=True, encoding="utf-8"
        ).strip()
    except subprocess.CalledProcessError as exc:
        detail = exc.output.strip() or "git command failed"
        raise SystemExit(detail) from exc


def latest_tag() -> str | None:
    try:
        tag = subprocess.check_output(
            ["git", "describe", "--tags", "--abbrev=0", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
        ).strip()
    except subprocess.CalledProcessError:
        return None
    return tag or None


def classify(subject: str) -> tuple[str, str]:
    match = CONVENTIONAL_TYPE.match(subject)
    if not match:
        return "Changed", subject.strip()
    kind = match.group("kind").lower()
    return TYPE_TO_CATEGORY.get(kind, "Changed"), match.group("summary").strip()


def collect_commits(range_expression: str) -> dict[str, list[str]]:
    raw = run_git("log", "--no-merges", "--format=%H%x00%s", range_expression)
    grouped = {category: [] for category in CATEGORIES}
    for record in raw.splitlines():
        if not record:
            continue
        commit, separator, subject = record.partition("\x00")
        if not separator:
            continue
        category, summary = classify(subject.replace("\r", " ").replace("\n", " "))
        safe_summary = summary.replace("|", "\\|").strip()
        grouped[category].append(f"- {safe_summary} (`{commit[:7]}`)")
    return grouped


def render(grouped: dict[str, list[str]], tag: str | None) -> str:
    boundary = f"since `{tag}`" if tag else "from the repository history (no reachable tag found)"
    lines = [
        "# Changelog",
        "",
        f"Generated {dt.datetime.now(dt.UTC).date().isoformat()} {boundary}.",
        "",
    ]
    for category in CATEGORIES:
        lines.append(f"## {category}")
        items = grouped[category]
        lines.extend(items or ["- No changes in this category."])
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default="CHANGELOG.md",
        help="Markdown file to write (default: CHANGELOG.md)",
    )
    parser.add_argument(
        "--since-tag",
        help="Use an explicit tag instead of the latest reachable tag",
    )
    args = parser.parse_args()

    if run_git("rev-parse", "--is-inside-work-tree") != "true":
        raise SystemExit("Run this command inside a Git working tree.")
    tag = args.since_tag or latest_tag()
    range_expression = f"{tag}..HEAD" if tag else "HEAD"
    changelog = render(collect_commits(range_expression), tag)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(changelog, encoding="utf-8")
    print(f"Wrote {output} from {range_expression}.")


if __name__ == "__main__":
    main()
