# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Behaviour of the standards_sync package: where it finds the source and its targets."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from conftest import write_standards

import standards_sync as sync
from standards_sync import discovery

# --- discovery ----------------------------------------------------------------


def test_the_environment_names_the_source(home: Path, source: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STANDARDS_REPO", str(source))
    assert sync.find_canonical_source() == source


def test_an_explicit_source_that_is_missing_is_not_replaced(home: Path, tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.setenv("STANDARDS_REPO", str(tmp_path / "missing"))
    assert sync.find_canonical_source() is None
    for argv in (["--check"], ["--install-hooks"], ["--push"]):
        monkeypatch.setattr(sys, "argv", ["standards-sync", *argv])
        assert sync.main() == 1
        assert f"STANDARDS_REPO={tmp_path / 'missing'} does not hold the standards" in capsys.readouterr().err


def test_the_source_is_found_in_the_home_folder(home: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    detached = tmp_path / "detached" / "bin" / "standards-sync"
    detached.parent.mkdir(parents=True)
    monkeypatch.setattr(discovery, "__file__", str(detached))
    assert sync.find_canonical_source() is None
    write_standards(home / "Code")
    assert sync.find_canonical_source() == home / "Code"
    clone = home / "Code" / "Public" / "Python" / "standards"  # wherever the dotfiles' standards_repo puts it
    write_standards(clone)
    for name in sync.STANDARD_FILES:
        (home / "Code" / name).unlink()
        (home / "Code" / name).symlink_to(clone / name)
    assert sync.find_canonical_source() == clone  # the clone ~/Code links to, which has the .git


def test_the_clone_wins_over_copies_in_code(home: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # A host whose ~/Code holds plain copies, not links: the clone is still the source.
    detached = tmp_path / "detached" / "bin" / "standards-sync"
    detached.parent.mkdir(parents=True)
    monkeypatch.setattr(discovery, "__file__", str(detached))
    write_standards(home / "Code", body="old")
    clone = home / "Code" / "Public" / "Python" / "standards"
    write_standards(clone)
    assert sync.find_canonical_source() == clone


def test_the_dotfiles_checkout_is_a_source(home: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    dotfiles = tmp_path / "dotfiles"
    write_standards(dotfiles / "defaults" / "Code")
    script = dotfiles / "bin" / "standards-sync"
    script.parent.mkdir(parents=True)
    monkeypatch.setattr(discovery, "__file__", str(script))
    assert sync.find_canonical_source() == dotfiles / "defaults" / "Code"


def test_the_old_name_still_finds_the_targets(home: Path, source: Path) -> None:
    assert sync.get_target_dirs(source) == sync.target_dirs(source)


def test_the_environment_names_the_targets(home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    a, b = tmp_path / "a", tmp_path / "b"
    monkeypatch.setenv("STANDARDS_TARGETS", f"{a}{os.pathsep} {os.pathsep}{b}")
    assert sync.target_dirs(tmp_path) == [("a", a), ("b", b)]


def test_default_targets_are_existing_dirs_and_workspace(home: Path, source: Path) -> None:
    (home / ".dotfiles" / "defaults" / "Code").mkdir(parents=True)
    assert sync.target_dirs(source) == [
        ("Workspace Root", home / "Code"),
        ("Chezmoi Dotfiles", home / ".dotfiles" / "defaults" / "Code"),
    ]


def test_default_targets_skip_the_source_itself(home: Path) -> None:
    code = home / "Code"
    write_standards(code)
    assert sync.target_dirs(code) == []


@pytest.mark.parametrize("variable", ["MISE_DATA_DIR", "XDG_DATA_HOME", ""])
def test_no_dotfiles_copy_is_a_target_when_mise_installed_the_dotfiles(
    source: Path, home: Path, monkeypatch: pytest.MonkeyPatch, variable: str
) -> None:
    """Such a machine applies the installed release: a clone beside it is not in use."""
    (home / "Code").mkdir()
    (home / ".dotfiles" / "defaults" / "Code").mkdir(parents=True)
    data = {"MISE_DATA_DIR": home / "m", "XDG_DATA_HOME": home / "x" / "mise", "": home / ".local/share/mise"}[variable]
    if variable:
        monkeypatch.setenv(variable, str(home / {"MISE_DATA_DIR": "m", "XDG_DATA_HOME": "x"}[variable]))
    assert [label for label, _ in sync.target_dirs(source)] == ["Workspace Root", "Chezmoi Dotfiles"]
    (data / "installs" / "github-sebastienrousseau-dotfiles" / "0.2.581").mkdir(parents=True)
    assert [label for label, _ in sync.target_dirs(source)] == ["Workspace Root"]
