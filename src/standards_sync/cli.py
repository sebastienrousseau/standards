# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Standards sync: keeps the canonical standards, ~/Code and the dotfiles (chezmoi) copies identical."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .check import check_sync
from .discovery import find_canonical_source, get_target_dirs
from .hooks import install_hooks
from .release import WORKTREE, is_revision, released_files, resolve_ref
from .transfer import pull_sync, push_sync

EPILOG = """\
environment:
  STANDARDS_REPO     the canonical source directory; when set, the only one
  STANDARDS_TARGETS  target directories separated by the path separator (:),
                     replacing the default ~/Code and dotfiles targets

exit status:
  0  in sync (or, for --check, no source found), or every file pushed or pulled
  1  drift, a kept edit or [STALE] copy, a file or hook not written, an
     existing hook kept, no source, or a STANDARDS_REPO without the standards
"""


def build_parser() -> argparse.ArgumentParser:
    """The command-line interface; also the source of the manpage and completions."""
    parser = argparse.ArgumentParser(
        prog="standards-sync",
        description=__doc__,
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--check", action="store_true", help="Check for drift without modifying files")
    parser.add_argument("-q", "--quiet", action="store_true", help="Quiet mode: suppress output unless drift detected")
    parser.add_argument("--push", action="store_true", help="Push canonical repo standards to all targets")
    parser.add_argument("--force", action="store_true", help="Push over edits made in place, or pull [STALE] copies")
    parser.add_argument("--pull", action="store_true", help="Pull standards from workspace root into repo")
    parser.add_argument("--install-hooks", action="store_true", help="Install git post-commit and post-merge hooks")
    parser.add_argument(
        "--ref",
        metavar="REF",
        help=f"Read the standards at REF, a tag or commit of the source (default: its newest v* tag; "
        f"{WORKTREE}: its working tree)",
    )
    return parser


def _warn_contradictions(args: argparse.Namespace) -> None:
    """Warn, on standard error, about options that do nothing together."""
    named = [c for c in ("install_hooks", "pull", "check", "push") if getattr(args, c)]
    flags = [f"--{c.replace('_', '-')}" for c in named]
    later = "this will be an error in a future release"
    if len(named) > 1:
        print(f"standards-sync: {' and '.join(flags)} together: running {flags[0]} only; {later}", file=sys.stderr)
    if args.force and named[:1] not in (["push"], ["pull"], []):
        print(f"standards-sync: --force has no effect without --push or --pull; {later}", file=sys.stderr)


def _source_error(args: argparse.Namespace, src_dir: Path | None) -> str | None:
    """Why the source cannot be used as the command line asks, if it cannot."""
    if src_dir is None and "STANDARDS_REPO" in os.environ:
        return f"STANDARDS_REPO={os.environ['STANDARDS_REPO']} does not hold the standards"
    if src_dir is not None and args.ref not in (None, WORKTREE) and not is_revision(src_dir, args.ref):
        return f"--ref {args.ref} is not a revision of {src_dir}"
    return None


def _run(args: argparse.Namespace, src_dir: Path | None, files: Path | None) -> int:
    """Run the command named on the command line, reading the standards from `files`."""
    targets = get_target_dirs(src_dir) if src_dir else []

    if args.install_hooks:
        return install_hooks(src_dir)
    if args.pull:
        return pull_sync(src_dir, force=args.force, files=files)
    if args.check:
        return check_sync(files, targets, quiet=args.quiet, agents_home=Path.home())

    return push_sync(src_dir, targets, force=args.force, files=files)


def main() -> int:
    """Run the command named on the command line; push when none is."""
    args = build_parser().parse_args()
    _warn_contradictions(args)

    src_dir = find_canonical_source()
    error = _source_error(args, src_dir)
    if error:
        print(f"standards-sync: {error}", file=sys.stderr)
        return 1
    ref = resolve_ref(src_dir, args.ref) if src_dir else None
    if src_dir and not (args.quiet or args.install_hooks):
        print(f"Reading the standards from {src_dir} {f'at {ref}' if ref else '(working tree)'}\n")
    with released_files(src_dir, ref) as files:
        return _run(args, src_dir, files)
