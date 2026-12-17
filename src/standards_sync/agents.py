# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Agent entry files: each agent's user-level instructions lead to AGENTS.md (AGENTS.md section 10.2).

An agent reads its own file in every session, so one that does not point to
the standards leaves the agent without them. `--check` reports such a file
as drift; a missing file is not drift, since the agent may not be installed.
standards-sync only reads these files: the dotfiles write them.
"""

from __future__ import annotations

import re
from pathlib import Path

# Relative to the home directory; the Codex file may also be the standard itself.
AGENT_FILES = (".claude/CLAUDE.md", ".codex/AGENTS.md", ".gemini/GEMINI.md")
_STANDARD_ITSELF = ".codex/AGENTS.md"
_IMPORT = re.compile(r"(?:^|\s)@\S*AGENTS\.md\b")


def points_to_agents(text: str, home: Path) -> bool:
    """Whether `text` names ~/Code/AGENTS.md, or imports an AGENTS.md with `@`."""
    return "~/Code/AGENTS.md" in text or f"{home}/Code/AGENTS.md" in text or bool(_IMPORT.search(text))


def _title(canonical: Path | None) -> str | None:
    """The first line of the canonical AGENTS.md, which a copy of the standard starts with."""
    try:
        return (canonical / "AGENTS.md").read_text(encoding="utf-8").splitlines()[0] if canonical else None
    except (OSError, IndexError):
        return None


def _state(home: Path, rel: str, title: str | None) -> str:
    """One agent file's state: "absent", "ok" or "unlinked"."""
    try:
        text = (home / rel).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "absent"
    if points_to_agents(text, home) or (rel == _STANDARD_ITSELF and title and text.splitlines()[:1] == [title]):
        return "ok"
    return "unlinked"


def agent_file_states(home: Path, canonical: Path | None) -> list[tuple[str, str]]:
    """Each agent file under `home` that exists, as ("ok" or "unlinked", path relative to `home`)."""
    title = _title(canonical)
    states = [(_state(home, rel, title), rel) for rel in AGENT_FILES]
    return [(state, rel) for state, rel in states if state != "absent"]
