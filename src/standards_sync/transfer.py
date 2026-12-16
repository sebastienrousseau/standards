# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Push and pull: copying the standards without losing an edit made in place."""

from __future__ import annotations

import filecmp
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

from .discovery import STANDARD_FILES, get_target_dirs


def published_blobs(src_dir: Path, fname: str) -> set[str]:
    """Every version of `fname` this repository has committed, as git blob ids."""
    git = shutil.which("git")
    if git is None:
        return set()
    # The argv is fixed apart from paths this script chose; no shell is involved.
    log = subprocess.run(  # noqa: S603
        [git, "-C", str(src_dir), "log", "--raw", "--no-abbrev", "--format=", "--", fname],
        capture_output=True,
        text=True,
        check=False,
    ).stdout
    return {line.split()[3] for line in log.splitlines() if line.startswith(":")}


def blob_of(path: Path) -> str:
    """The git blob id of a file's current content, as `git hash-object` gives it."""
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def safe_to_overwrite(src_dir: Path, src: Path, dst: Path) -> bool:
    """Whether pushing `src` over `dst` loses nothing.

    It does not when `dst` is missing, already matches, or holds a version
    this repository once published. Any other content was edited in place
    (in ~/Code or a dotfiles copy) and is newer than the canonical source as
    far as anyone can tell: a push that overwrote it once replaced the
    workspace's AGENTS.md with an October copy. Such a file is kept.
    """
    if not dst.exists() or filecmp.cmp(src, dst, shallow=False):
        return True
    return blob_of(dst) in published_blobs(src_dir, src.name)


def atomic_copy(src: Path, dst: Path) -> None:
    """Copy `src` over `dst` (through a link) by renaming a temporary copy, never half written."""
    real = dst.resolve() if dst.is_symlink() else dst
    if real.exists() and not os.access(real, os.W_OK):
        # A rename would replace a read-only file that a write could not change.
        raise PermissionError(f"[Errno 13] Permission denied: '{real}'")
    tmp = real.with_name(f".{real.name}.standards-sync.tmp")
    try:
        shutil.copy2(src, tmp)
        os.replace(tmp, real)
    finally:
        tmp.unlink(missing_ok=True)


def is_same_file(a: Path, b: Path) -> bool:
    """Whether `a` and `b` are one file, as when a target links to the source.

    Copying a file onto itself fails (shutil.SameFileError), and there is
    nothing to copy: a linked target is always in sync.
    """
    try:
        return a.exists() and b.exists() and os.path.samefile(a, b)
    except OSError:
        return False


def _push_one(src_dir: Path, fname: str, dst: Path, force: bool) -> str:
    """Push one standard file to `dst`: "copied", "linked", "kept", "error" or "absent"."""
    src = src_dir / fname
    try:
        if not src.is_file():
            return "absent"
        if is_same_file(src, dst):
            print(f"  [LINKED]  {fname}")
            return "linked"
        if not force and not safe_to_overwrite(src_dir, src, dst):
            print(
                f"  [KEPT] {fname}: edited here, not a published version; "
                "--pull to adopt it, --push --force to overwrite"
            )
            return "kept"
        atomic_copy(src, dst)
        print(f"  [COPIED] {fname}")
    except (OSError, PermissionError) as e:
        print(f"  [ERROR] {fname}: {e}")
        return "error"
    return "copied"


def push_file(src_dir: Path, fname: str, dst: Path, force: bool) -> bool:
    """Push one standard file to `dst`; return True when an edit was kept."""
    return _push_one(src_dir, fname, dst, force) == "kept"


def _push_target(src_dir: Path, label: str, target_dir: Path, force: bool) -> list[str]:
    """Push every standard file into one target; return each file's outcome."""
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except (OSError, PermissionError) as e:
        print(f"Cannot update {label} ({target_dir}): {e}")
        return ["error"] * len(STANDARD_FILES)
    print(f"Updating: {label} ({target_dir})")
    outcomes = [_push_one(src_dir, fname, target_dir / fname, force) for fname in STANDARD_FILES]
    print()
    return outcomes


def push_sync(src_dir: Path | None, targets: list[tuple[str, Path]], force: bool = False) -> int:
    """Propagate canonical repo files to all target destinations.

    A target file edited in place is kept and reported, unless `force`:
    adopt it with --pull, or overwrite it with --push --force. A target
    that links to the source is reported as linked and left alone.
    """
    if src_dir is None:
        print("Cannot push: no standards source directory located.")
        return 1
    print(f"Synchronizing {len(STANDARD_FILES)} standard files to {len(targets)} targets...\n")
    outcomes = [o for label, target_dir in targets for o in _push_target(src_dir, label, target_dir, force)]
    kept, errors = outcomes.count("kept"), outcomes.count("error")
    if kept:
        print(f"Push synchronization kept {kept} file(s) edited in place; nothing of them was overwritten.")
    if errors:
        print(f"Push synchronization could not write {errors} file(s); see [ERROR] and Cannot update above.")
    if kept or errors:
        return 1
    print("Push synchronization complete.")
    return 0


def is_stale(src_dir: Path, src: Path, dst: Path) -> bool:
    """Whether `src` is an earlier published version of `dst`: left behind, not edited."""
    return (
        dst.is_file()
        and not filecmp.cmp(src, dst, shallow=False)
        and blob_of(src) in published_blobs(src_dir, dst.name)
    )


def _pull_one(src_dir: Path, code_dir: Path, fname: str, force: bool) -> str:
    """Pull one file from ~/Code: "pulled", "linked", "stale", "error" or "absent"."""
    src, dst = code_dir / fname, src_dir / fname
    try:
        if not src.is_file():
            return "absent"
        if is_same_file(src, dst):
            print(f"  [LINKED]  {fname}")
            return "linked"
        if not force and is_stale(src_dir, src, dst):
            print(f"  [STALE] {fname}: an earlier published version; not pulled (--pull --force to adopt it)")
            return "stale"
        atomic_copy(src, dst)
        print(f"  [PULLED] {fname}")
    except (OSError, PermissionError) as e:
        print(f"  [ERROR] {fname}: {e}")
        return "error"
    return "pulled"


def pull_sync(src_dir: Path | None, force: bool = False) -> int:
    """Pull edits from ~/Code into the source, then push; [STALE] files only with `force`."""
    if src_dir is None:
        print("Cannot pull: no standards destination directory located.")
        return 1

    code_dir = Path.home() / "Code"
    if not code_dir.exists():
        print(f"Workspace root not found: {code_dir}")
        return 1

    print(f"Pulling standards from workspace root ({code_dir}) into repo...\n")
    stale = [_pull_one(src_dir, code_dir, fname, force) for fname in STANDARD_FILES].count("stale")
    print("\nPull complete. Running push to update dotfiles mirrors...")
    pushed = push_sync(src_dir, [t for t in get_target_dirs(src_dir) if t[0] != "Workspace Root"])
    return 1 if stale else pushed
