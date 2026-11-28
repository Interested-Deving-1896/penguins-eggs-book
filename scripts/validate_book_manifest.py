#!/usr/bin/env python3
"""Validate generation metadata and local navigation targets without publishing."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)


def resolve_inside(base: Path, relative: str, repository_root: Path, label: str, errors: list[str]) -> Path | None:
    candidate = (base / relative).resolve()
    try:
        candidate.relative_to(repository_root)
    except ValueError:
        fail(f"{label} must remain inside the repository", errors)
        return None
    return candidate


def validate(root: Path, manifest_path: Path) -> list[str]:
    errors: list[str] = []
    root = root.resolve()
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Cannot read manifest {manifest_path}: {exc}"]

    if not isinstance(manifest, dict):
        return ["manifest root must be a JSON object"]
    if manifest.get("schema_version") != 1:
        fail("schema_version must be 1", errors)
    if manifest.get("generation") not in {"modern", "legacy"}:
        fail("generation must be 'modern' or 'legacy'", errors)

    book = manifest.get("book", {})
    source = manifest.get("software_source", {})
    if not all(isinstance(value, dict) for value in (book, source)):
        return ["book and software_source must be JSON objects"]
    upstream = source.get("upstream_provenance", {})
    build = manifest.get("build", {})
    publication = manifest.get("publication", {})
    if not all(isinstance(value, dict) for value in (upstream, build, publication)):
        return ["upstream_provenance, build, and publication must be JSON objects"]

    for label, value in (
        ("book.repository", book.get("repository")),
        ("book.canonical_source_root", book.get("canonical_source_root")),
        ("book.navigation_file", book.get("navigation_file")),
        ("software_source.repository", source.get("repository")),
        ("software_source.ref", source.get("ref")),
        ("software_source.upstream_provenance.repository", upstream.get("repository")),
        ("software_source.upstream_provenance.ref", upstream.get("ref")),
        ("build.engine", build.get("engine")),
        ("build.source_directory", build.get("source_directory")),
        ("build.output_directory", build.get("output_directory")),
    ):
        if not isinstance(value, str) or not value.strip():
            fail(f"{label} must be a non-empty string", errors)

    if upstream.get("direction") != "read-only":
        fail("upstream_provenance.direction must be 'read-only'", errors)

    if publication.get("enabled") is True:
        if not publication.get("site_url") or not publication.get("base_path"):
            fail("enabled publication requires explicit site_url and base_path", errors)
    elif publication.get("enabled") not in {False, None}:
        fail("publication.enabled must be a boolean", errors)

    canonical_root = resolve_inside(
        root, str(book.get("canonical_source_root", ".")), root,
        "book.canonical_source_root", errors
    )
    if canonical_root is None:
        return errors
    if not canonical_root.is_dir():
        fail(f"book.canonical_source_root is not a directory: {canonical_root}", errors)
        return errors

    source_root = resolve_inside(
        canonical_root, str(build.get("source_directory", ".")), root,
        "build.source_directory", errors
    )
    if source_root is None:
        return errors
    if not source_root.is_dir():
        fail(f"build.source_directory is not a directory: {source_root}", errors)
        return errors

    output_root = resolve_inside(
        source_root, str(build.get("output_directory", "book")), root,
        "build.output_directory", errors
    )
    if output_root is None:
        return errors
    if output_root == source_root:
        fail("build.output_directory must not equal build.source_directory", errors)

    summary = resolve_inside(
        canonical_root, str(book.get("navigation_file", "SUMMARY.md")), root,
        "book.navigation_file", errors
    )
    if summary is None:
        return errors
    try:
        summary.relative_to(source_root)
    except ValueError:
        fail("book.navigation_file must be inside build.source_directory", errors)
        return errors
    if not summary.is_file():
        fail(f"navigation file does not exist: {book.get('navigation_file', 'SUMMARY.md')}", errors)
        return errors

    for line_number, line in enumerate(summary.read_text(encoding="utf-8").splitlines(), 1):
        for match in LINK_RE.finditer(line):
            raw_target = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
            parsed = urlsplit(raw_target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            target_path = unquote(parsed.path)
            candidate = resolve_inside(
                summary.parent, target_path, root,
                f"{book.get('navigation_file', 'SUMMARY.md')}:{line_number}: target", errors
            )
            if candidate is None:
                continue
            if not candidate.exists():
                fail(f"{book.get('navigation_file', 'SUMMARY.md')}:{line_number}: missing navigation target: {raw_target}", errors)

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("config/book-generation.json"),
    )
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = args.manifest if args.manifest.is_absolute() else root / args.manifest
    errors = validate(root, manifest)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Book preflight failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print("Book generation manifest and local SUMMARY.md targets are valid.")
    print("Publication remains disabled; this check does not deploy anything.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
