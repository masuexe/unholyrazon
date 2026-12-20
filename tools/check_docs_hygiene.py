#!/usr/bin/env python3
"""Static documentation hygiene guard.

Checks:
1. Every Markdown document under docs/ (except docs/README.md) is linked from docs/README.md.
2. No Markdown files live under src/ outside src/acs_source/ (prevents docs leaking into PK3s).
3. All relative Markdown links in checked docs resolve to existing paths.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FENCE_RE = re.compile(r"```.*?```", re.S)
ROOT_DOCS = ("AGENTS.md", "LESSONS.md", "README.md", "CHANGELOG.md", "CHANGELOG.zh-CN.md", "CREDITS.md", "LICENSE.md")


def main() -> int:
    errors: list[str] = []

    docs_dir = REPO / "docs"
    docs_index = docs_dir / "README.md"
    if not docs_index.is_file():
        print("docs-hygiene: missing docs/README.md", file=sys.stderr)
        return 1

    index_text = docs_index.read_text(encoding="utf-8")
    docs_files = sorted(docs_dir.rglob("*.md"))
    for doc in docs_files:
        if doc == docs_index:
            continue
        rel = doc.relative_to(docs_dir).as_posix()
        if rel not in index_text:
            errors.append(f"orphan doc not indexed in docs/README.md: docs/{rel}")

    src_dir = REPO / "src"
    if src_dir.is_dir():
        for md in sorted(src_dir.rglob("*.md")):
            rel = md.relative_to(src_dir).as_posix()
            if not rel.startswith("acs_source/"):
                errors.append(f"markdown file under src/ would leak into PK3: src/{rel}")

    checked_files: list[Path] = list(docs_files)
    checked_files.extend(sorted((REPO / "tools").glob("*.md")))
    if (REPO / "examples").is_dir():
        checked_files.extend(sorted((REPO / "examples").glob("*/README.md")))
    for name in ROOT_DOCS:
        p = REPO / name
        if p.is_file():
            checked_files.append(p)

    for md in checked_files:
        text = FENCE_RE.sub("", md.read_text(encoding="utf-8"))
        for match in LINK_RE.finditer(text):
            raw = match.group(1).strip()
            if not raw or raw.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = raw.split("#", 1)[0].strip()
            if not target:
                continue
            resolved = (md.parent / target).resolve()
            if not resolved.exists():
                rel_md = md.relative_to(REPO).as_posix()
                errors.append(f"broken relative link in {rel_md}: {raw}")

    if errors:
        for err in errors:
            print(f"docs-hygiene: {err}", file=sys.stderr)
        return 1

    print(f"docs-hygiene: ok ({len(docs_files)} docs indexed, {len(checked_files)} markdown files checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
