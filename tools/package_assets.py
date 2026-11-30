"""Synchronize canonical public assets into wheel package data before building.

This builder-only command performs no downloads or model calls. ``--check``
detects missing, obsolete, or changed resources without changing any file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

_TREES = ("plugin", "docs", "benchmarks", "registries")
_REQUIRED_TREES = ("plugin", "docs", "benchmarks")
_SUFFIXES = frozenset(
    {".md", ".json", ".html", ".css", ".js", ".svg", ".png", ".xml", ".txt", ".toml", ".yml", ".yaml"}
)
_BUILDER_DOCS = frozenset({"architecture.md", "exploration.md", "plan.md"})


def _linked(path: Path) -> bool:
    """Recognize symlinks and Windows reparse points, including junctions."""
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _files(directory: Path) -> tuple[Path, ...]:
    """Enumerate regular files without traversing any linked directories."""
    if _linked(directory) or not directory.is_dir():
        raise ValueError(f"asset directory must be a regular directory: {directory}")
    result: list[Path] = []
    for current, directories, files in os.walk(directory, followlinks=False):
        parent = Path(current)
        for name in (*directories, *files):
            if _linked(parent / name):
                raise ValueError(f"linked asset paths are not allowed: {parent / name}")
        for name in files:
            candidate = parent / name
            if not candidate.is_file():
                raise ValueError(f"asset must be a regular file: {candidate}")
            result.append(candidate)
    return tuple(sorted(result))


def _included(relative: Path) -> bool:
    if any(part.startswith(".") and part != ".claude-plugin" for part in relative.parts):
        return False
    if "__pycache__" in relative.parts or relative.suffix.lower() not in _SUFFIXES:
        return False
    return relative.as_posix() not in {f"docs/{name}" for name in _BUILDER_DOCS}


def synchronize(root: Path, *, check: bool = False) -> tuple[str, ...]:
    """Copy eligible assets, returning all differences; check mode is read-only.

    Sources remain authoritative. The destination is entirely generated and
    must not contain hand-edited files. Changes are validated before writes.
    """
    root = root.resolve(strict=True)
    for name in _REQUIRED_TREES:
        if not (root / name).is_dir():
            raise ValueError(f"missing required canonical asset tree: {name}")
    expected: dict[str, bytes] = {}
    for name in _TREES:
        directory = root / name
        if directory.exists():
            for source in _files(directory):
                relative = source.relative_to(root)
                if _included(relative):
                    expected[relative.as_posix()] = source.read_bytes()
    manifest = {
        "schema_version": 1,
        "files": {
            name: hashlib.sha256(content).hexdigest() for name, content in sorted(expected.items())
        },
    }
    expected["asset-manifest.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode()
    destination = root / "src/context_xray/resources"
    for ancestor in (root / "src", root / "src/context_xray", destination):
        if ancestor.exists() and _linked(ancestor):
            raise ValueError(f"linked destination is not allowed: {ancestor}")
    actual = (
        {
            path.relative_to(destination).as_posix(): path.read_bytes()
            for path in _files(destination)
        }
        if destination.exists()
        else {}
    )
    differences = tuple(
        name
        for name in sorted(expected.keys() | actual.keys())
        if expected.get(name) != actual.get(name)
    )
    if not check:
        for name in differences:
            target = destination / name
            if name not in expected:
                target.unlink()
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected[name])
    return differences


def main(argv: list[str] | None = None) -> int:
    """Run the builder asset command with a machine-independent project root."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        differences = synchronize(args.root, check=args.check)
    except (OSError, ValueError) as exc:
        print(f"Asset synchronization failed: {exc}", file=sys.stderr)
        return 2
    for name in differences:
        print(name)
    if args.check and differences:
        return 1
    print("Package assets match canonical files." if args.check else "Package assets synchronized.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
