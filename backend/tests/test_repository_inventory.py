from __future__ import annotations

import importlib.util
from pathlib import Path


SCRIPT_PATH = Path(__file__).parents[2] / "scripts" / "repository_inventory.py"


def _load_inventory_module():
    spec = importlib.util.spec_from_file_location("repository_inventory", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_inventory_tree_is_stable_hashes_bytes_and_respects_exclusions(tmp_path):
    module = _load_inventory_module()
    (tmp_path / "z.txt").write_bytes(b"z")
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "b.txt").write_bytes(b"content")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "private").write_bytes(b"never inventory")
    excluded = tmp_path / "linked-worktree"
    excluded.mkdir()
    (excluded / "capture.json").write_bytes(b"never inventory")

    rows = module.inventory_tree(tmp_path, excluded_roots={excluded})

    assert [row.path for row in rows] == ["a/b.txt", "z.txt"]
    assert rows[0].size_bytes == 7
    assert rows[0].sha256 == (
        "ed7002b439e9ac845f22357d822bac1444730fbdb6016d3ec9432297b9ec9f73"
    )
    assert all(row.mtime_ns > 0 for row in rows)


def test_write_csv_refuses_to_overwrite_without_replace(tmp_path):
    module = _load_inventory_module()
    output = tmp_path / "inventory.csv"
    rows = [
        module.InventoryRow(
            path="a.txt",
            size_bytes=1,
            mtime_ns=1,
            sha256="abc",
            git_state="untracked",
        )
    ]

    module.write_csv(rows, output)

    try:
        module.write_csv(rows, output)
    except FileExistsError:
        pass
    else:
        raise AssertionError("existing manifest must not be overwritten")

    module.write_csv(rows, output, replace=True)
    assert output.read_text(encoding="utf-8").splitlines()[0] == (
        "path,size_bytes,mtime_ns,sha256,git_state,classification,target,tracked,reason"
    )
