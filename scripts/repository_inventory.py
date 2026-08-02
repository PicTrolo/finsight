#!/usr/bin/env python3
"""Create deterministic, hash-backed repository file inventories."""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
from pathlib import Path
from typing import Iterable, NamedTuple


class InventoryRow(NamedTuple):
    path: str
    size_bytes: int
    mtime_ns: int
    sha256: str
    git_state: str = "unknown"
    classification: str = ""
    target: str = ""
    tracked: str = ""
    reason: str = ""


CSV_FIELDS = list(InventoryRow._fields)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git_paths(root: Path, *args: str) -> set[str]:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        return set()
    return {
        item.decode("utf-8", errors="surrogateescape")
        for item in result.stdout.split(b"\0")
        if item
    }


def git_state_map(root: Path) -> dict[str, str]:
    states: dict[str, str] = {}
    for path in _git_paths(root, "ls-files", "-z"):
        states[path] = "tracked"
    for path in _git_paths(root, "ls-files", "--others", "--exclude-standard", "-z"):
        states[path] = "untracked"
    for path in _git_paths(
        root,
        "ls-files",
        "--others",
        "--ignored",
        "--exclude-standard",
        "-z",
    ):
        states[path] = "ignored"
    return states


def inventory_tree(
    root: Path,
    *,
    excluded_roots: set[Path] | None = None,
) -> list[InventoryRow]:
    root = root.resolve()
    excluded = {path.resolve() for path in (excluded_roots or set())}
    states = git_state_map(root)
    rows: list[InventoryRow] = []

    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        resolved = path.resolve()
        if any(resolved == item or item in resolved.parents for item in excluded):
            continue
        relative = path.relative_to(root)
        if relative.parts and relative.parts[0] == ".git":
            continue
        if not path.is_file() or path.is_symlink():
            continue
        stat = path.stat()
        relative_text = relative.as_posix()
        rows.append(
            InventoryRow(
                path=relative_text,
                size_bytes=stat.st_size,
                mtime_ns=stat.st_mtime_ns,
                sha256=_sha256(path),
                git_state=states.get(relative_text, "unknown"),
            )
        )
    return rows


def write_csv(
    rows: Iterable[InventoryRow],
    output: Path,
    *,
    replace: bool = False,
) -> None:
    if output.exists() and not replace:
        raise FileExistsError(f"Refusing to overwrite existing manifest: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow(row._asdict())


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--exclude", action="append", type=Path, default=[])
    parser.add_argument("--replace", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    root = args.root.resolve()
    excluded = {
        path.resolve() if path.is_absolute() else (root / path).resolve()
        for path in args.exclude
    }
    write_csv(
        inventory_tree(root, excluded_roots=excluded),
        args.output,
        replace=args.replace,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
