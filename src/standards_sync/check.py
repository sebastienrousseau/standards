# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The drift check: every target compared with the source, byte for byte."""

from __future__ import annotations

import difflib
import hashlib
import os
import sys
from pathlib import Path

from .agents import agent_file_states
from .discovery import STANDARD_FILES


def compute_hash(path: Path) -> str:
    """Compute SHA-256 digest of a file."""
    try:
        if not path.is_file():
            return ""
        h = hashlib.sha256()
        with path.open("rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()
    except (OSError, PermissionError):
        return ""


def _say(quiet: bool, *lines: str) -> None:
    """Print `lines` unless `quiet`."""
    if not quiet:
        print(*lines, sep="\n")


_STATE_LINE = {
    "missing": "  [MISSING] {}",
    "drifted": "  [DRIFTED] {}",
    "ok": "  [OK]      {}",
    "linked": "  [LINKED]  {} -> {} (not a released copy)",
}


def _file_state(src: Path, dst: Path) -> str:
    """Compare `dst` with `src`: "skip", "linked", "missing", "drifted" or "ok".

    A link is drift whatever it points to: a target holds a released copy,
    and a link into the source shows its working tree, not a release.
    """
    try:
        src_hash = compute_hash(src) if src.is_file() else ""
        if src_hash and dst.is_symlink():
            return "linked"
        if src_hash and not dst.exists():
            return "missing"
    except OSError:
        return "skip"
    dst_hash = compute_hash(dst) if src_hash else ""
    if not dst_hash:
        return "skip"
    return "ok" if src_hash == dst_hash else "drifted"


def _print_diff(src: Path, dst: Path, fname: str, label: str) -> None:
    """Print the first lines of a unified diff from `src` to `dst`."""
    try:
        src_lines = src.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
        dst_lines = dst.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    except OSError:
        return
    diff = difflib.unified_diff(
        src_lines,
        dst_lines,
        fromfile=f"standards/{fname}",
        tofile=f"{label}/{fname}",
        n=2,
    )
    print("".join(list(diff)[:15]))


def check_target_file(src: Path, dst: Path, fname: str, label: str, quiet: bool) -> bool:
    """Check a single target file against source. Return True if drifted."""
    state = _file_state(src, dst)
    if state == "skip":
        return False
    _say(quiet, _STATE_LINE[state].format(fname, os.readlink(dst) if state == "linked" else ""))
    if state == "drifted" and not quiet:
        _print_diff(src, dst, fname, label)
    return state != "ok"


def _check_target(src_dir: Path, label: str, target_dir: Path, quiet: bool) -> int:
    """Check every standard file in one target; return its drift count."""
    _say(quiet, f"Target: {label} ({target_dir})")
    try:
        if not target_dir.exists():
            _say(quiet, f"  [MISSING] Target directory does not exist: {target_dir}\n")
            return 1
    except OSError:
        return 0
    drift = sum(check_target_file(src_dir / f, target_dir / f, f, label, quiet) for f in STANDARD_FILES)
    _say(quiet, "")
    return drift


def _check_agents(home: Path, canonical: Path, quiet: bool) -> int:
    """Report each agent entry file under `home`; return how many skip AGENTS.md."""
    states = agent_file_states(home, canonical)
    _say(quiet, f"Agent entry files ({home})")
    for state, rel in states:
        line = f"  [OK]      ~/{rel}" if state == "ok" else f"  [UNLINKED] ~/{rel} does not point to AGENTS.md"
        _say(quiet, line)
    _say(quiet, "")
    return [state for state, _ in states].count("unlinked")


def _colour() -> bool:
    """Whether to colour output: on a terminal, unless NO_COLOR is set (no-color.org)."""
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ


def _report_drift(drift_count: int, quiet: bool) -> int:
    """Print the outcome of a check and return its exit status."""
    if drift_count == 0:
        _say(quiet, "All standards are synchronized.")
        return 0
    if quiet:
        warning = f"⚠️  [standards] Drift detected across ~/Code or dotfiles ({drift_count} discrepancy)."
        print(f"\033[0;33m{warning}\033[0m" if _colour() else warning)
        print("   Run 'standards-sync' to auto-heal or 'standards-sync --check' to inspect diffs.")
    else:
        print(f"Synchronization check failed with {drift_count} drift(s).")
    return 1


def check_sync(
    src_dir: Path | None, targets: list[tuple[str, Path]], quiet: bool = False, agents_home: Path | None = None
) -> int:
    """Verify all targets match source files byte-for-byte. Return 0 if in sync, 1 if drifted.

    With `agents_home`, the agent entry files under it must also point to
    AGENTS.md; the command line passes the home directory.
    """
    if src_dir is None:
        _say(quiet, "No standards source directory located.")
        return 0
    _say(
        quiet,
        f"Checking synchronization for {len(STANDARD_FILES)} standard files across {len(targets)} target{"s" * (len(targets) != 1)}...\n",
    )
    drift_count = sum(_check_target(src_dir, label, target_dir, quiet) for label, target_dir in targets)
    if agents_home is not None:
        drift_count += _check_agents(agents_home, src_dir, quiet)
    return _report_drift(drift_count, quiet)
