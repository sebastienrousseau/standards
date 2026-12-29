# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The API breakage check, against a throwaway repository with release tags."""

from __future__ import annotations

import subprocess
from pathlib import Path

import check_api
import pytest
from conftest import GIT, git_commit

PACKAGE = Path("src") / "standards_sync"
REEXPORT = "from .core import keep\n\n__all__ = ['keep']\n"


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "repo"
    (root / "scripts").mkdir(parents=True)
    (root / PACKAGE).mkdir(parents=True)
    (root / "README.md").write_text("x\n")
    subprocess.run([*GIT, "init", "-q", str(root)], check=True)
    git_commit(root, "no sync.py yet")
    subprocess.run([*GIT, "-C", str(root), "update-ref", "refs/tags/v0.0.1", "HEAD"], check=True)
    monkeypatch.setattr(check_api, "ROOT", root)
    return root


def _package(root: Path, core: str) -> None:
    """The working tree's package: `core` in a submodule, re-exported."""
    (root / PACKAGE / "__init__.py").write_text(REEXPORT)
    (root / PACKAGE / "core.py").write_text(core)


def _tag(root: Path, tag: str) -> None:
    git_commit(root, tag)
    subprocess.run([*GIT, "-C", str(root), "update-ref", f"refs/tags/{tag}", "HEAD"], check=True)


def test_without_a_release_there_is_nothing_to_compare(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert check_api.baseline_tag() is None
    assert check_api.main() == 0
    assert "nothing to compare" in capsys.readouterr().out


def test_only_a_changed_api_is_reported(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (repo / "scripts" / "sync.py").write_text("def keep(a):\n    return a\n\n\ndef gone():\n    return 1\n")
    _tag(repo, "v0.0.2")
    assert check_api.baseline_tag() == "v0.0.2"
    _package(repo, "def keep(a):\n    return a\n")
    (repo / PACKAGE / "__init__.py").write_text("from .core import keep\n\n\ndef gone():\n    return 1\n")
    assert check_api.main() == 0
    assert "no breaking change since v0.0.2" in capsys.readouterr().out
    _package(repo, "def keep(a, b):\n    return a\n")
    assert check_api.main() == 1
    out = capsys.readouterr().out
    assert "gone" in out
    assert "keep" in out


def test_a_package_release_is_the_baseline(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (repo / "scripts" / "sync.py").write_text("def keep(a):\n    return a\n")
    _tag(repo, "v0.0.2")
    (repo / "scripts" / "sync.py").unlink()
    _package(repo, "def keep(a):\n    return a\n")
    _tag(repo, "v0.0.3")
    assert check_api.baseline_tag() == "v0.0.3"
    assert check_api.main() == 0
    _package(repo, "def keep(a, b):\n    return a\n")
    assert check_api.main() == 1
    assert capsys.readouterr().out.count("Parameter was added as required") == 1
