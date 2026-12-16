# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Behaviour of the standards_sync package: agent entry files lead to AGENTS.md (AGENTS.md section 10.2)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from conftest import write_standards

import standards_sync as sync

UNLINKED = "[UNLINKED] ~/.claude/CLAUDE.md does not point to AGENTS.md"


def _write(home: Path, rel: str, text: str) -> Path:
    path = home / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def _check(monkeypatch: pytest.MonkeyPatch, source: Path, target: Path, *argv: str) -> int:
    write_standards(target)
    monkeypatch.setenv("STANDARDS_REPO", str(source))
    monkeypatch.setenv("STANDARDS_TARGETS", str(target))
    monkeypatch.setattr(sys, "argv", ["standards-sync", "--check", *argv])
    return sync.main()


@pytest.fixture
def run_check(source: Path, home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """`standards-sync --check` with extra options, on an in-sync target and the fake home."""
    return lambda *argv: _check(monkeypatch, source, tmp_path / "t", *argv)


def test_check_reports_an_agent_file_that_skips_agents_md(source, home, tmp_path, monkeypatch, capsys) -> None:
    _write(home, ".claude/CLAUDE.md", "# My preferences\n\nBe concise.\n")
    assert _check(monkeypatch, source, tmp_path / "t") == 1
    out = capsys.readouterr().out
    assert UNLINKED in out
    assert "failed with 1 drift(s)" in out
    assert _check(monkeypatch, source, tmp_path / "t", "-q") == 1
    assert "(1 discrepancy)" in capsys.readouterr().out


@pytest.mark.parametrize(
    "case",
    [
        (".claude/CLAUDE.md", "# Preferences\n\n@~/Code/AGENTS.md\n"),
        (".claude/CLAUDE.md", "See @/srv/standards/AGENTS.md first.\n"),
        (".claude/CLAUDE.md", "Read ~/Code/AGENTS.md before anything.\n"),
        (".codex/AGENTS.md", "Follow ~/Code/AGENTS.md.\n"),
        (".codex/AGENTS.md", "AGENTS.md v1\n\nthe standard itself, as copied\n"),
        (".gemini/GEMINI.md", "Read ~/Code/AGENTS.md first.\n"),
    ],
)
def test_agent_files_that_point_to_agents_md_are_ok(case: tuple[str, str], home: Path, run_check, capsys) -> None:
    rel, text = case
    _write(home, rel, text)
    assert run_check() == 0
    assert f"[OK]      ~/{rel}" in capsys.readouterr().out


@pytest.mark.parametrize("rel", [".codex/AGENTS.md", ".gemini/GEMINI.md"])
def test_other_agent_files_are_checked_too(rel: str, home: Path, run_check, capsys) -> None:
    _write(home, rel, "# Instructions of my own\n")
    assert run_check() == 1
    assert f"[UNLINKED] ~/{rel} does not point to AGENTS.md" in capsys.readouterr().out


def test_missing_or_unreadable_agent_files_are_not_drift(source, home, tmp_path, monkeypatch, capsys) -> None:
    assert _check(monkeypatch, source, tmp_path / "t") == 0
    assert "[UNLINKED]" not in capsys.readouterr().out
    (home / ".claude" / "CLAUDE.md").mkdir(parents=True)  # not a file
    unreadable = _write(home, ".gemini/GEMINI.md", "no pointer\n")
    unreadable.chmod(0o000)
    try:
        assert _check(monkeypatch, source, tmp_path / "t") == 0
    finally:
        unreadable.chmod(0o600)


def test_check_sync_reads_agent_files_only_when_asked(source: Path, home: Path, tmp_path: Path) -> None:
    _write(home, ".claude/CLAUDE.md", "no pointer\n")
    target = tmp_path / "t"
    write_standards(target)
    assert sync.check_sync(source, [("T", target)]) == 0
    assert sync.check_sync(source, [("T", target)], agents_home=home) == 1
    assert sync.agent_file_states(home, None) == [("unlinked", ".claude/CLAUDE.md")]
