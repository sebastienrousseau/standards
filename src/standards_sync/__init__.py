# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""standards-sync keeps the canonical standards, ~/Code and the dotfiles copies identical.

The modules: `discovery` (the source and the targets), `release` (the
released text to compare and push), `agents` (the agents' entry files),
`check` (drift), `transfer` (push and pull), `hooks` (git hooks) and
`cli` (the command line). Every public name is importable from the
package itself, as it was from the single file it was split from
(docs/adr/0006).
"""

from __future__ import annotations

from .agents import AGENT_FILES, agent_file_states
from .check import check_sync, check_target_file, compute_hash
from .cli import EPILOG, build_parser, main
from .discovery import STANDARD_FILES, find_canonical_source, get_target_dirs, target_dirs
from .hooks import install_hooks
from .release import WORKTREE, newest_tag, released_files, resolve_ref
from .transfer import (
    atomic_copy,
    blob_of,
    is_same_file,
    is_stale,
    published_blobs,
    pull_sync,
    push_file,
    push_sync,
    safe_to_overwrite,
)

__all__ = [
    "AGENT_FILES",
    "EPILOG",
    "STANDARD_FILES",
    "WORKTREE",
    "agent_file_states",
    "atomic_copy",
    "blob_of",
    "build_parser",
    "check_sync",
    "check_target_file",
    "compute_hash",
    "find_canonical_source",
    "get_target_dirs",
    "install_hooks",
    "is_same_file",
    "is_stale",
    "main",
    "newest_tag",
    "published_blobs",
    "pull_sync",
    "push_file",
    "push_sync",
    "released_files",
    "resolve_ref",
    "safe_to_overwrite",
    "target_dirs",
]
