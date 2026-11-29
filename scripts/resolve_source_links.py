#!/usr/bin/env python3
"""Resolve repository URL placeholders in synced documentation README files."""

from __future__ import annotations

import argparse
from pathlib import Path
from urllib.parse import quote


def resolve_source_links(root: Path, repository: str, ref: str) -> int:
    if not repository or repository.count("/") != 1 or any(part in {"", ".", ".."} for part in repository.split("/")):
        raise ValueError("repository must be in owner/name form")
    if not ref or ref.startswith("-") or any(ord(ch) < 32 for ch in ref):
        raise ValueError("ref must be a non-empty Git ref")
    encoded_ref = quote(ref, safe="/._-")
    replacements = {
        "{{REPO_BLOB}}": f"https://github.com/{repository}/blob/{encoded_ref}",
        "{{REPO_TREE}}": f"https://github.com/{repository}/tree/{encoded_ref}",
    }
    changed = 0
    for readme in sorted(root.glob("*/README.md")):
        original = readme.read_text(encoding="utf-8")
        updated = original
        for marker, url in replacements.items():
            updated = updated.replace(marker, url)
        if updated != original:
            readme.write_text(updated, encoding="utf-8")
            changed += 1
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--ref", required=True)
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error(f"documentation root does not exist: {args.root}")
    changed = resolve_source_links(args.root, args.repository, args.ref)
    print(f"Resolved source repository links in {changed} README file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
