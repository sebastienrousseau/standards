# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Git hooks: a commit or a pull in the source checkout pushes the standards."""

from __future__ import annotations

from pathlib import Path

# ~/Code alone: a clone of another repository changes through its own history,
# and files changed in it would stop that clone's next pull.
HOOK = '#!/bin/sh\n# Auto-sync the released standards to ~/Code\nSTANDARDS_TARGETS="$HOME/Code" standards-sync --push\n'
# What this command installed before; replaced, where any other hook is kept.
OLD_HOOKS = ("#!/bin/sh\n# Auto-sync standards to workspace root and dotfiles\nstandards-sync --push\n",)


def install_hooks(src_dir: Path | None) -> int:
    """Install git post-commit and post-merge hooks to auto-sync on commit/pull."""
    if src_dir is None:
        print("Cannot install hooks: no standards directory located.")
        return 1

    hooks_dir = src_dir / ".git" / "hooks"
    if not hooks_dir.exists():
        print(f"Git hooks directory not found at {hooks_dir}")
        return 1

    status = 0
    for hook_name in ("post-commit", "post-merge"):
        hook_path = hooks_dir / hook_name
        try:
            if hook_path.is_file() and hook_path.read_text(encoding="utf-8") not in (HOOK, *OLD_HOOKS):
                print(f"Kept existing hook {hook_path}: add 'standards-sync --push' to it, or remove it and rerun")
                status = 1
                continue
            hook_path.write_text(HOOK, encoding="utf-8")
            hook_path.chmod(0o755)
            print(f"Installed hook: {hook_path}")
        except (OSError, PermissionError) as e:
            print(f"Cannot install hook {hook_name}: {e}")
            return 1

    return status
