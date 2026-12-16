#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Fail on a breaking change to standards_sync's public Python API since the last release.

The baseline is the newest release tag that contains the package
(src/standards_sync) or, before 0.0.23, the single file it was split from
(scripts/sync.py, docs/adr/0006). With no such tag yet there is nothing to
compare against, and the check says so and passes. The command-line contract
is pinned separately, by tests/test_sync.py::test_cli_options_are_stable.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import griffe

ROOT = Path(__file__).resolve().parents[1]
# Where the API lived, newest first: (path in the tree, module name, search path).
LAYOUTS = (
    ("src/standards_sync/__init__.py", "standards_sync", "src"),
    ("scripts/sync.py", "sync", "scripts"),
)


def _git(*args: str) -> str:
    git = shutil.which("git") or "git"
    # A fixed git argv on this repository; no shell is involved.
    result = subprocess.run([git, "-C", str(ROOT), *args], capture_output=True, text=True, check=False)  # noqa: S603
    return result.stdout if result.returncode == 0 else ""


def _layout(tag: str) -> tuple[str, str] | None:
    """The module name and search path of the API in `tag`'s tree, if it has one."""
    for path, module, search_path in LAYOUTS:
        if _git("ls-tree", "--name-only", tag, path).strip():
            return module, search_path
    return None


def baseline_tag() -> str | None:
    """The newest v* tag whose tree holds the package or scripts/sync.py."""
    for tag in _git("tag", "--list", "v*", "--sort=-v:refname").split():
        if _layout(tag):
            return tag
    return None


def breakages(old: griffe.Module, new: griffe.Module) -> list[str]:
    """Each breaking change from `old` to `new`, explained once.

    griffe compares an object with an alias to it by presence only, so a
    function moved into a submodule and re-exported by the package would
    never be compared with its old signature. `old` is therefore also
    compared with each submodule, where the functions are defined, counting
    what changed there but not what lives in another submodule.
    """
    found = list(griffe.find_breaking_changes(old, new))
    for submodule in new.modules.values():
        changed = griffe.find_breaking_changes(old, submodule)
        found += [b for b in changed if b.kind is not griffe.BreakageKind.OBJECT_REMOVED]
    return list(dict.fromkeys(b.explain() for b in found))


def main() -> int:
    """Compare the working tree's package with the baseline release."""
    tag = baseline_tag()
    if tag is None:
        print("api: no release contains standards_sync yet; nothing to compare")
        return 0
    module, search_path = _layout(tag) or LAYOUTS[0][1:]
    old = griffe.load_git(module, ref=tag, repo=ROOT, search_paths=[search_path])
    new = griffe.load("standards_sync", search_paths=[str(ROOT / "src")])
    found = breakages(old, new)
    for breakage in found:
        print(f"api: {breakage}")
    if not found:
        print(f"api: no breaking change since {tag}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
