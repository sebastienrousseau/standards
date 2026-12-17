# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The canonical text: the source's newest release, not its working tree (docs/adr/0007).

Agents read the copies as instructions, so a copy holds what was released,
never whatever branch the clone has checked out. When the source is a git
clone with a v* tag, the standards are read from the newest such tag, or
from the revision --ref names; --ref WORKTREE, a source without git, or one
without a tag, reads the working tree as before.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from .discovery import STANDARD_FILES

WORKTREE = "WORKTREE"


def _git(src_dir: Path, *args: str) -> subprocess.CompletedProcess[bytes] | None:
    """Run git in `src_dir`; None when git is not installed."""
    git = shutil.which("git")
    if git is None:
        return None
    # The argv is fixed apart from the source path and a ref; no shell is involved.
    return subprocess.run([git, "-C", str(src_dir), *args], capture_output=True, check=False)  # noqa: S603


def newest_tag(src_dir: Path) -> str | None:
    """The source's newest v* tag, by version order; None without git or a tag."""
    result = _git(src_dir, "tag", "--list", "v*", "--sort=-v:refname")
    tags = result.stdout.decode().split() if result is not None and result.returncode == 0 else []
    return tags[0] if tags else None


def is_revision(src_dir: Path, ref: str) -> bool:
    """Whether `ref` names a commit in the source's repository."""
    result = _git(src_dir, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{ref}^{{commit}}")
    return result is not None and result.returncode == 0


def resolve_ref(src_dir: Path, ref: str | None) -> str | None:
    """The revision to read: `ref`, or the newest tag when it is None; None for the working tree."""
    if ref == WORKTREE:
        return None
    return ref or newest_tag(src_dir)


def export(src_dir: Path, ref: str, dest: Path) -> None:
    """Write each standard file as it is at `ref` into `dest`; a file absent there is skipped."""
    for fname in STANDARD_FILES:
        result = _git(src_dir, "show", f"{ref}:./{fname}")
        if result is not None and result.returncode == 0:
            (dest / fname).write_bytes(result.stdout)


@contextmanager
def released_files(src_dir: Path | None, ref: str | None) -> Iterator[Path | None]:
    """The directory to read the standards from: a temporary copy of `ref`, or `src_dir` when ref is None."""
    if src_dir is None or ref is None:
        yield src_dir
        return
    with tempfile.TemporaryDirectory(prefix="standards-sync-") as tmp:
        export(src_dir, ref, Path(tmp))
        yield Path(tmp)
