# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Standards sync: keeps the canonical standards, ~/Code and the dotfiles (chezmoi) copies identical."""

from __future__ import annotations

import argparse
import os
import sys

from .check import check_sync
from .discovery import find_canonical_source, get_target_dirs
from .hooks import install_hooks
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


def main() -> int:
    """Run the command named on the command line; push when none is."""
    args = build_parser().parse_args()
    _warn_contradictions(args)

    src_dir = find_canonical_source()
    if src_dir is None and "STANDARDS_REPO" in os.environ:
        repo = os.environ["STANDARDS_REPO"]
        print(f"standards-sync: STANDARDS_REPO={repo} does not hold the standards", file=sys.stderr)
        return 1
    targets = get_target_dirs(src_dir) if src_dir else []

    if args.install_hooks:
        return install_hooks(src_dir)
    if args.pull:
        return pull_sync(src_dir, force=args.force)
    if args.check:
        return check_sync(src_dir, targets, quiet=args.quiet)

    return push_sync(src_dir, targets, force=args.force)
