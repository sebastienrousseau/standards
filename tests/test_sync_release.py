# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Behaviour of the standards_sync package: targets hold released copies, not links (ADR 0007)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import GIT, git_commit, git_tag, write_standards

import standards_sync as sync


def _link_target(target: Path, source: Path) -> None:
    """Make every standard file in `target` a symbolic link into `source`."""
    target.mkdir(parents=True, exist_ok=True)
    for name in sync.STANDARD_FILES:
        (target / name).symlink_to(source / name)


def _run(monkeypatch: pytest.MonkeyPatch, source: Path, target: Path, *argv: str) -> int:
    monkeypatch.setenv("STANDARDS_REPO", str(source))
    monkeypatch.setenv("STANDARDS_TARGETS", str(target))
    monkeypatch.setattr(sys, "argv", ["standards-sync", *argv])
    return sync.main()


def _unreleased_edit(source: Path) -> None:
    """v1 is released as v0.0.1; the working tree has moved AGENTS.md on to v2."""
    git_tag(source, "v0.0.1")
    (source / "AGENTS.md").write_text("AGENTS.md v2\n")


# --- check: a link is not a released copy (F2) --------------------------------


def test_check_reports_links_into_the_source(source: Path, tmp_path: Path, capsys) -> None:
    target = tmp_path / "t"
    _link_target(target, source)
    assert sync.check_sync(source, [("T", target)]) == 1
    out = capsys.readouterr().out
    assert f"[LINKED]  AGENTS.md -> {source / 'AGENTS.md'} (not a released copy)" in out
    assert "[OK]" not in out
    assert f"failed with {len(sync.STANDARD_FILES)} drift(s)" in out


def test_check_reports_a_dangling_link(source: Path, tmp_path: Path, capsys) -> None:
    target = tmp_path / "t"
    write_standards(target)
    (target / "AGENTS.md").unlink()
    (target / "AGENTS.md").symlink_to(tmp_path / "nowhere")
    assert sync.check_sync(source, [("T", target)], quiet=True) == 1
    assert "(1 discrepancy)" in capsys.readouterr().out


# --- the canonical text is the newest release (F1) ----------------------------


def test_check_compares_with_the_newest_tag(source: Path, home: Path, tmp_path: Path, monkeypatch, capsys) -> None:
    _unreleased_edit(source)
    target = tmp_path / "t"
    write_standards(target)
    assert _run(monkeypatch, source, target, "--check") == 0
    out = capsys.readouterr().out
    assert "[OK]      AGENTS.md" in out
    assert "at v0.0.1" in out
    assert "across 1 target..." in out
    assert _run(monkeypatch, source, target, "--check", "--ref", "WORKTREE") == 1
    assert "[DRIFTED] AGENTS.md" in capsys.readouterr().out


def test_the_newest_tag_wins(source: Path, home: Path, tmp_path: Path, monkeypatch, capsys) -> None:
    git_tag(source, "v0.0.9")
    write_standards(source, body="v2")
    git_commit(source, "v2")
    git_tag(source, "v0.0.10")
    target = tmp_path / "t"
    write_standards(target, body="v2")
    assert _run(monkeypatch, source, target, "--check") == 0
    assert _run(monkeypatch, source, target, "--check", "--ref", "v0.0.9") == 1
    assert "at v0.0.9" in capsys.readouterr().out


def test_push_writes_the_released_text(source: Path, home: Path, tmp_path: Path, monkeypatch) -> None:
    _unreleased_edit(source)
    target = tmp_path / "t"
    assert _run(monkeypatch, source, target, "--push") == 0
    assert (target / "AGENTS.md").read_text() == "AGENTS.md v1\n"
    assert _run(monkeypatch, source, target, "--push", "--ref", "WORKTREE") == 0
    assert (target / "AGENTS.md").read_text() == "AGENTS.md v2\n"
    assert _run(monkeypatch, source, target, "--push") == 1  # v2 is not published: kept
    assert (target / "AGENTS.md").read_text() == "AGENTS.md v2\n"
    git_commit(source, "v2")  # published, not released
    assert _run(monkeypatch, source, target, "--push") == 0
    assert (target / "AGENTS.md").read_text() == "AGENTS.md v1\n"


def test_a_release_the_checkout_never_merged_is_published(
    source: Path, home: Path, tmp_path: Path, monkeypatch
) -> None:
    """A nightly job fetches the tags and leaves the branch behind: the next release must still arrive."""
    target = tmp_path / "t"
    for version in ("v0.0.2", "v0.0.3"):
        subprocess.run([*GIT, "-C", str(source), "checkout", "-q", "-b", version[1:]], check=True)
        write_standards(source, body=version)
        git_commit(source, version)
        git_tag(source, version)
        subprocess.run([*GIT, "-C", str(source), "checkout", "-q", "-"], check=True)
        subprocess.run([*GIT, "-C", str(source), "branch", "-qD", version[1:]], check=True)
        assert _run(monkeypatch, source, target, "--push") == 0
        assert (target / "AGENTS.md").read_text() == f"AGENTS.md {version}\n"


def test_a_file_missing_from_the_release_is_skipped(source: Path, home: Path, tmp_path: Path, monkeypatch) -> None:
    (source / "GEMINI.md").unlink()
    git_commit(source, "drop GEMINI.md")
    git_tag(source, "v0.0.1")
    target = tmp_path / "t"
    assert _run(monkeypatch, source, target, "--push") == 0
    assert not (target / "GEMINI.md").exists()


def test_without_a_tag_or_git_the_working_tree_is_canonical(source: Path, home: Path, tmp_path, monkeypatch) -> None:
    target = tmp_path / "t"
    (source / "AGENTS.md").write_text("AGENTS.md v2\n")
    assert sync.released_files(source, None).__enter__() == source
    git_tag(source, "v0.0.1")
    monkeypatch.setattr(sync.release.shutil, "which", lambda _name: None)
    write_standards(target)
    (target / "AGENTS.md").write_text("AGENTS.md v2\n")
    assert _run(monkeypatch, source, target, "--check") == 0


def test_an_unknown_ref_is_an_error(source: Path, home: Path, tmp_path: Path, monkeypatch, capsys) -> None:
    assert _run(monkeypatch, source, tmp_path / "t", "--check", "--ref", "v9.9.9") == 1
    assert "--ref v9.9.9 is not a revision of" in capsys.readouterr().err
    monkeypatch.setattr(sync.release.shutil, "which", lambda _name: None)
    assert _run(monkeypatch, source, tmp_path / "t", "--push", "--ref", "v9.9.9") == 1
    assert not (tmp_path / "t").exists()


# --- push: a link becomes a released copy -------------------------------------


def test_push_replaces_a_link_with_a_file(source: Path, home: Path, tmp_path: Path, monkeypatch, capsys) -> None:
    _unreleased_edit(source)
    target = tmp_path / "t"
    _link_target(target, source)
    assert _run(monkeypatch, source, target, "--push") == 0
    out = capsys.readouterr().out
    assert f"[COPIED] AGENTS.md: replaced the link to {source / 'AGENTS.md'} with a copy" in out
    for name in sync.STANDARD_FILES:
        assert not (target / name).is_symlink()
        assert (target / name).read_text() == f"{name} v1\n"
    assert (source / "AGENTS.md").read_text() == "AGENTS.md v2\n"  # the link, not its target, was replaced
    assert sorted(p.name for p in target.iterdir()) == sorted(sync.STANDARD_FILES)
    assert _run(monkeypatch, source, target, "--check") == 0


def test_push_replaces_a_link_to_another_file(source: Path, tmp_path: Path) -> None:
    target, elsewhere = tmp_path / "t", tmp_path / "elsewhere"
    write_standards(target)
    write_standards(elsewhere, body="edited elsewhere")
    (target / "AGENTS.md").unlink()
    (target / "AGENTS.md").symlink_to(elsewhere / "AGENTS.md")
    assert sync.push_sync(source, [("T", target)]) == 0
    assert not (target / "AGENTS.md").is_symlink()
    assert (target / "AGENTS.md").read_text() == "AGENTS.md v1\n"
    assert (elsewhere / "AGENTS.md").read_text() == "AGENTS.md edited elsewhere\n"


def test_a_link_that_cannot_be_replaced_is_an_error(source: Path, tmp_path: Path, capsys) -> None:
    target = tmp_path / "t"
    _link_target(target, source)
    target.chmod(0o500)
    try:
        assert sync.push_sync(source, [("T", target)]) == 1
    finally:
        target.chmod(0o700)
    assert "[ERROR] AGENTS.md" in capsys.readouterr().out
    assert all((target / name).is_symlink() for name in sync.STANDARD_FILES)
    assert not [p for p in target.iterdir() if p.name.startswith(".")]


def test_pull_pushes_the_released_text_to_the_mirrors(source: Path, home: Path, tmp_path, monkeypatch) -> None:
    _unreleased_edit(source)
    write_standards(home / "Code", body="edited")
    mirror = tmp_path / "mirror"
    assert _run(monkeypatch, source, mirror, "--pull") == 0
    assert (source / "AGENTS.md").read_text() == "AGENTS.md edited\n"
    assert (mirror / "AGENTS.md").read_text() == "AGENTS.md v1\n"
    assert os.access(mirror / "AGENTS.md", os.R_OK)
