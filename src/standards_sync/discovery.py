# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Source discovery: the directory holding the standards, and the targets they go to."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

STANDARD_FILES = (
    "AGENTS.md",
    "DIAGRAM-STANDARD.md",
    "GEMINI.md",
    "IMPLEMENTATION-PLAN-TEMPLATE.md",
    "MCP-SERVER-STANDARD.md",
    "PR-TEMPLATE.md",
    "README-TEMPLATE.md",
    "REPO-STANDARD.md",
    "WEBSITE-STANDARD.md",
)


def _holds_standards(directory: Path, readable: bool = True) -> bool:
    """Whether `directory` holds AGENTS.md (and, if `readable`, can read it)."""
    agents = directory / "AGENTS.md"
    try:
        if not (directory.is_dir() and agents.is_file()):
            return False
        if readable:
            with agents.open("rb") as f:
                f.read(1)
    except OSError:
        return False
    return True


def _source_candidates() -> Iterator[tuple[Path, bool]]:
    """Directories that may hold the standards, in order, with whether to test a read."""
    # First check if invoked from within a dotfiles or standards git checkout
    for parent in Path(__file__).resolve().parents:
        yield parent / "defaults" / "Code", True
        yield parent, True
    home, linked = Path.home(), Path.home() / "Code" / STANDARD_FILES[0]  # may link into the dotfiles' clone
    for candidate in (
        *([_resolved(linked).parent] if linked.is_symlink() else []),  # that clone; ~/Code has no .git
        home / "Code" / "Public" / "Python" / "standards",
        home / "Code",
        home / ".dotfiles" / "defaults" / "Code",
        home / ".local" / "share" / "chezmoi" / "defaults" / "Code",
    ):
        yield candidate, True


def find_canonical_source() -> Path | None:
    """The source holding the standards; STANDARDS_REPO, when set, is the only candidate."""
    if "STANDARDS_REPO" in os.environ:
        explicit = Path(os.environ["STANDARDS_REPO"])
        return explicit if _holds_standards(explicit, readable=False) else None
    return next((c for c, readable in _source_candidates() if _holds_standards(c, readable)), None)


def _env_targets(value: str) -> list[tuple[str, Path]]:
    """Targets named in STANDARDS_TARGETS, separated by os.pathsep."""
    targets: list[tuple[str, Path]] = []
    for item in value.split(os.pathsep):
        p = Path(item.strip())
        # Blank after Path normalises it ("./ /" is Path(" ")): ignore it too.
        if item.strip() and str(p).strip():
            targets.append((p.name or "Custom Target", p))
    return targets


def _resolved(path: Path) -> Path:
    """`path` resolved, or as given when it cannot be (a symlink loop)."""
    try:
        return path.resolve()
    except (OSError, RuntimeError):
        return path


def _is_target(path: Path) -> bool:
    """Whether `path` exists, or is a ~/Code that a push may create."""
    try:
        return path.exists() or (path.parent.exists() and path.name == "Code")
    except OSError:
        return False


def _mise_has_the_dotfiles() -> bool:
    """Whether mise installed the dotfiles, so that no clone of them is in use."""
    data = os.environ.get("MISE_DATA_DIR")
    share = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    installs = (Path(data) if data else share / "mise") / "installs"
    return (installs / "github-sebastienrousseau-dotfiles").is_dir()


def target_dirs(src_dir: Path) -> list[tuple[str, Path]]:
    """Return configured sync target directories with descriptive labels."""
    if "STANDARDS_TARGETS" in os.environ:
        return _env_targets(os.environ["STANDARDS_TARGETS"])

    home = Path.home()
    code_dir = home / "Code"
    all_targets: list[tuple[str, Path]] = [("Workspace Root", code_dir)]
    if not _mise_has_the_dotfiles():
        all_targets += [
            ("Chezmoi Dotfiles", home / ".dotfiles" / "defaults" / "Code"),
            ("Dotfiles Workspace", code_dir / "Public" / "Shell" / "dotfiles" / "defaults" / "Code"),
            ("Chezmoi Local Share", home / ".local" / "share" / "chezmoi" / "defaults" / "Code"),
        ]

    targets: list[tuple[str, Path]] = []
    seen: set[Path] = {_resolved(src_dir)}
    for label, p in all_targets:
        p_resolved = _resolved(p)
        if p_resolved in seen or not _is_target(p):
            continue
        seen.add(p_resolved)
        targets.append((label, p))
    return targets


# Deprecated: call target_dirs. The old name stays for those who still use it.
def get_target_dirs(src_dir: Path) -> list[tuple[str, Path]]:
    """Return what `target_dirs` returns."""
    return target_dirs(src_dir)


def counted_targets(targets: list[tuple[str, Path]]) -> str:
    """How many targets there are, in words: "1 target", "2 targets"."""
    return "1 target" if len(targets) == 1 else f"{len(targets)} targets"
