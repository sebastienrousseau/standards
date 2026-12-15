# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Behaviour of scripts/sync.py: discovery, drift checks, push, pull, hooks."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
import sync
from conftest import git_commit, write_standards

# --- discovery ----------------------------------------------------------------


def test_source_from_environment(home: Path, source: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STANDARDS_REPO", str(source))
    assert sync.find_canonical_source() == source


def test_an_explicit_source_that_is_missing_is_not_replaced(home: Path, tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.setenv("STANDARDS_REPO", str(tmp_path / "missing"))
    assert sync.find_canonical_source() is None
    for argv in (["--check"], ["--install-hooks"], ["--push"]):
        monkeypatch.setattr(sys, "argv", ["standards-sync", *argv])
        assert sync.main() == 1
        assert f"STANDARDS_REPO={tmp_path / 'missing'} does not hold the standards" in capsys.readouterr().err


def test_source_from_home_candidates(home: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    detached = tmp_path / "detached" / "bin" / "standards-sync"
    detached.parent.mkdir(parents=True)
    monkeypatch.setattr(sync, "__file__", str(detached))
    assert sync.find_canonical_source() is None
    write_standards(home / "Code")
    assert sync.find_canonical_source() == home / "Code"
    clone = home / "Code" / "Public" / "Python" / "standards"  # wherever the dotfiles' standards_repo puts it
    write_standards(clone)
    for name in sync.STANDARD_FILES:
        (home / "Code" / name).unlink()
        (home / "Code" / name).symlink_to(clone / name)
    assert sync.find_canonical_source() == clone  # the clone ~/Code links to, which has the .git


def test_source_from_dotfiles_checkout(home: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    dotfiles = tmp_path / "dotfiles"
    write_standards(dotfiles / "defaults" / "Code")
    script = dotfiles / "bin" / "standards-sync"
    script.parent.mkdir(parents=True)
    monkeypatch.setattr(sync, "__file__", str(script))
    assert sync.find_canonical_source() == dotfiles / "defaults" / "Code"


def test_targets_from_environment(home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    a, b = tmp_path / "a", tmp_path / "b"
    monkeypatch.setenv("STANDARDS_TARGETS", f"{a}{os.pathsep} {os.pathsep}{b}")
    assert sync.get_target_dirs(tmp_path) == [("a", a), ("b", b)]


def test_default_targets_are_existing_dirs_and_workspace(home: Path, source: Path) -> None:
    (home / ".dotfiles" / "defaults" / "Code").mkdir(parents=True)
    assert sync.get_target_dirs(source) == [
        ("Workspace Root", home / "Code"),
        ("Chezmoi Dotfiles", home / ".dotfiles" / "defaults" / "Code"),
    ]


def test_default_targets_skip_the_source_itself(home: Path) -> None:
    code = home / "Code"
    write_standards(code)
    assert sync.get_target_dirs(code) == []


# --- drift checks -------------------------------------------------------------


def test_compute_hash(tmp_path: Path) -> None:
    f = tmp_path / "f"
    assert sync.compute_hash(f) == ""
    f.write_bytes(b"abc")
    assert sync.compute_hash(f) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_check_target_file_states(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    src, dst = tmp_path / "src", tmp_path / "dst"
    assert sync.check_target_file(src, dst, "F", "T", quiet=False) is False
    src.write_text("one\n")
    assert sync.check_target_file(src, dst, "F", "T", quiet=False) is True
    dst.write_text("one\n")
    assert sync.check_target_file(src, dst, "F", "T", quiet=False) is False
    out = capsys.readouterr().out
    assert "[MISSING] F" in out
    assert "[OK]      F" in out


def test_check_target_file_prints_a_diff(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    src, dst = tmp_path / "src", tmp_path / "dst"
    src.write_text("one\n")
    dst.write_text("two\n")
    assert sync.check_target_file(src, dst, "F", "T", quiet=False) is True
    out = capsys.readouterr().out
    assert "[DRIFTED] F" in out
    assert "+++ T/F" in out
    assert "-one" in out
    assert "+two" in out


def test_check_target_file_quiet(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    src, dst = tmp_path / "src", tmp_path / "dst"
    src.write_text("one\n")
    dst.write_text("two\n")
    assert sync.check_target_file(src, dst, "F", "T", quiet=True) is True
    assert capsys.readouterr().out == ""


def test_check_sync_without_source(capsys: pytest.CaptureFixture[str]) -> None:
    assert sync.check_sync(None, []) == 0
    assert "No standards source" in capsys.readouterr().out


def test_check_sync_in_sync(source: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "t"
    write_standards(target)
    assert sync.check_sync(source, [("T", target)]) == 0
    assert "All standards are synchronized." in capsys.readouterr().out


def test_check_sync_reports_drift(source: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "t"
    write_standards(target, body="v2")
    missing = tmp_path / "missing"
    assert sync.check_sync(source, [("T", target), ("M", missing)]) == 1
    out = capsys.readouterr().out
    assert f"Target directory does not exist: {missing}" in out
    assert f"failed with {len(sync.STANDARD_FILES) + 1} drift(s)" in out


def test_check_sync_quiet_drift_warns_once(source: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert sync.check_sync(source, [("M", tmp_path / "missing")], quiet=True) == 1
    out = capsys.readouterr().out
    assert "Drift detected" in out
    assert "(1 discrepancy)" in out
    assert "Checking" not in out


def test_quiet_drift_warning_is_plain_unless_a_terminal(source: Path, tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    sync.check_sync(source, [("M", tmp_path / "missing")], quiet=True)
    assert "\033[" not in capsys.readouterr().out
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    sync.check_sync(source, [("M", tmp_path / "missing")], quiet=True)
    assert "\033[0;33m" in capsys.readouterr().out
    monkeypatch.setenv("NO_COLOR", "1")
    sync.check_sync(source, [("M", tmp_path / "missing")], quiet=True)
    assert "\033[" not in capsys.readouterr().out


def test_check_sync_quiet_in_sync_prints_nothing(source: Path, tmp_path: Path, capsys) -> None:
    target = tmp_path / "t"
    write_standards(target)
    assert sync.check_sync(source, [("T", target)], quiet=True) == 0
    assert capsys.readouterr().out == ""


# --- push ---------------------------------------------------------------------


def test_push_without_source(capsys: pytest.CaptureFixture[str]) -> None:
    assert sync.push_sync(None, []) == 1
    assert "Cannot push" in capsys.readouterr().out


def test_push_copies_into_missing_target(source: Path, tmp_path: Path) -> None:
    target = tmp_path / "new" / "Code"
    assert sync.push_sync(source, [("T", target)]) == 0
    for name in sync.STANDARD_FILES:
        assert (target / name).read_text() == (source / name).read_text()


def test_push_overwrites_a_published_version(source: Path, tmp_path: Path) -> None:
    target = tmp_path / "t"
    write_standards(target)
    write_standards(source, body="v2")
    git_commit(source, "v2")
    assert sync.push_sync(source, [("T", target)]) == 0
    assert (target / "AGENTS.md").read_text() == "AGENTS.md v2\n"


def test_push_keeps_an_edit_made_in_place(source: Path, tmp_path: Path, capsys) -> None:
    target = tmp_path / "t"
    write_standards(target)
    (target / "AGENTS.md").write_text("edited in place\n")
    assert sync.push_sync(source, [("T", target)]) == 1
    assert (target / "AGENTS.md").read_text() == "edited in place\n"
    out = capsys.readouterr().out
    assert "[KEPT] AGENTS.md" in out
    assert "kept 1 file(s)" in out


def test_push_force_overwrites_an_edit(source: Path, tmp_path: Path) -> None:
    target = tmp_path / "t"
    write_standards(target)
    (target / "AGENTS.md").write_text("edited in place\n")
    assert sync.push_sync(source, [("T", target)], force=True) == 0
    assert (target / "AGENTS.md").read_text() == "AGENTS.md v1\n"


def test_push_leaves_linked_targets_alone(source: Path, tmp_path: Path, capsys) -> None:
    target = tmp_path / "t"
    target.mkdir()
    for name in sync.STANDARD_FILES:
        (target / name).symlink_to(source / name)
    assert sync.push_sync(source, [("T", target)]) == 0
    assert capsys.readouterr().out.count("[LINKED]") == len(sync.STANDARD_FILES)


def test_push_reports_an_unwritable_target(source: Path, tmp_path: Path, capsys) -> None:
    blocker = tmp_path / "file"
    blocker.write_text("not a directory")
    assert sync.push_sync(source, [("T", blocker / "Code")]) == 1
    out = capsys.readouterr().out
    assert "Cannot update T" in out
    assert "complete" not in out


def test_push_reports_a_failed_copy(source: Path, tmp_path: Path, capsys) -> None:
    target = tmp_path / "t"
    target.mkdir()
    target.chmod(0o500)
    try:
        status = sync.push_sync(source, [("T", target)], force=True)
    finally:
        target.chmod(0o700)
    out = capsys.readouterr().out
    assert "[ERROR] AGENTS.md" in out
    assert status == 1
    assert f"could not write {len(sync.STANDARD_FILES)} file(s)" in out


def test_an_interrupted_copy_leaves_the_target_whole(source: Path, tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "t"
    write_standards(target)
    write_standards(source, body="v2")
    git_commit(source, "v2")

    def half_copy(src: Path, dst: Path) -> None:
        Path(dst).write_text("half")
        raise OSError("disk full")

    monkeypatch.setattr(sync.shutil, "copy2", half_copy)
    assert sync.push_sync(source, [("T", target)]) == 1
    assert (target / "AGENTS.md").read_text() == "AGENTS.md v1\n"
    assert sorted(p.name for p in target.iterdir()) == sorted(sync.STANDARD_FILES)


def test_push_writes_through_a_link_to_another_file(source: Path, tmp_path: Path) -> None:
    target, elsewhere = tmp_path / "t", tmp_path / "elsewhere"
    write_standards(target)
    write_standards(elsewhere)
    (target / "AGENTS.md").unlink()
    (target / "AGENTS.md").symlink_to(elsewhere / "AGENTS.md")
    write_standards(source, body="v2")
    git_commit(source, "v2")
    assert sync.push_sync(source, [("T", target)]) == 0
    assert (target / "AGENTS.md").is_symlink()
    assert (elsewhere / "AGENTS.md").read_text() == "AGENTS.md v2\n"


def test_push_skips_files_missing_from_source(source: Path, tmp_path: Path) -> None:
    (source / "GEMINI.md").unlink()
    target = tmp_path / "t"
    assert sync.push_sync(source, [("T", target)]) == 0
    assert not (target / "GEMINI.md").exists()


def test_blob_of_matches_git(source: Path) -> None:
    blob = sync.blob_of(source / "AGENTS.md")
    assert blob in sync.published_blobs(source, "AGENTS.md")
    assert len(blob) == 40


# --- pull ---------------------------------------------------------------------


def test_pull_without_source(capsys: pytest.CaptureFixture[str]) -> None:
    assert sync.pull_sync(None) == 1
    assert "Cannot pull" in capsys.readouterr().out


def test_pull_without_workspace(home: Path, source: Path, capsys) -> None:
    assert sync.pull_sync(source) == 1
    assert "Workspace root not found" in capsys.readouterr().out


def test_pull_adopts_workspace_edits_then_pushes(home: Path, source: Path, tmp_path, monkeypatch) -> None:
    write_standards(home / "Code", body="edited")
    (home / "Code" / "GEMINI.md").unlink()
    mirror = tmp_path / "mirror"
    monkeypatch.setenv("STANDARDS_TARGETS", str(mirror))
    assert sync.pull_sync(source) == 0
    assert (source / "AGENTS.md").read_text() == "AGENTS.md edited\n"
    assert (source / "GEMINI.md").read_text() == "GEMINI.md v1\n"
    assert (mirror / "AGENTS.md").read_text() == "AGENTS.md edited\n"


def test_pull_leaves_linked_files_alone(home: Path, source: Path, monkeypatch, capsys) -> None:
    code = home / "Code"
    code.mkdir()
    for name in sync.STANDARD_FILES:
        (code / name).symlink_to(source / name)
    monkeypatch.setenv("STANDARDS_TARGETS", "")
    assert sync.pull_sync(source) == 0
    assert capsys.readouterr().out.count("[LINKED]") == len(sync.STANDARD_FILES)


def _stale_workspace(home: Path, source: Path) -> None:
    """~/Code holds every file at v1; the source has moved AGENTS.md on to v2."""
    write_standards(home / "Code")
    (source / "AGENTS.md").write_text("AGENTS.md v2\n")
    git_commit(source, "v2")


def test_pull_refuses_an_earlier_published_version(home: Path, source: Path, tmp_path, monkeypatch, capsys) -> None:
    _stale_workspace(home, source)
    mirror = tmp_path / "mirror"
    write_standards(mirror)
    monkeypatch.setenv("STANDARDS_TARGETS", str(mirror))
    assert sync.pull_sync(source) == 1
    assert (source / "AGENTS.md").read_text() == "AGENTS.md v2\n"
    assert (mirror / "AGENTS.md").read_text() == "AGENTS.md v2\n"
    assert "[STALE] AGENTS.md" in capsys.readouterr().out


def test_pull_force_adopts_an_earlier_published_version(home: Path, source: Path, monkeypatch) -> None:
    _stale_workspace(home, source)
    monkeypatch.setenv("STANDARDS_TARGETS", "")
    monkeypatch.setenv("STANDARDS_REPO", str(source))
    monkeypatch.setattr(sys, "argv", ["standards-sync", "--pull", "--force"])
    assert sync.main() == 0
    assert (source / "AGENTS.md").read_text() == "AGENTS.md v1\n"


def test_pull_reports_a_failed_copy(home: Path, source: Path, monkeypatch, capsys) -> None:
    write_standards(home / "Code", body="edited")
    (source / "AGENTS.md").chmod(0o400)
    monkeypatch.setenv("STANDARDS_TARGETS", "")
    try:
        sync.pull_sync(source)
    finally:
        (source / "AGENTS.md").chmod(0o600)
    assert "[ERROR] AGENTS.md" in capsys.readouterr().out


# --- hooks and command line ---------------------------------------------------


def test_install_hooks(source: Path) -> None:
    assert sync.install_hooks(source) == 0
    for name in ("post-commit", "post-merge"):
        hook = source / ".git" / "hooks" / name
        assert hook.read_text().endswith("standards-sync --push\n")
        assert os.access(hook, os.X_OK)


def test_install_hooks_keeps_a_hook_it_did_not_write(source: Path, capsys) -> None:
    own = source / ".git" / "hooks" / "post-commit"
    own.parent.mkdir(parents=True, exist_ok=True)
    own.write_text("#!/bin/sh\necho my own hook\n")
    assert sync.install_hooks(source) == 1
    assert own.read_text() == "#!/bin/sh\necho my own hook\n"
    assert "Kept existing hook" in capsys.readouterr().out
    assert sync.install_hooks(source) == 1
    own.unlink()
    assert sync.install_hooks(source) == 0
    assert sync.install_hooks(source) == 0


def test_install_hooks_needs_a_git_checkout(tmp_path: Path, capsys) -> None:
    assert sync.install_hooks(None) == 1
    assert sync.install_hooks(tmp_path) == 1
    assert "Git hooks directory not found" in capsys.readouterr().out


def test_install_hooks_reports_a_failed_write(source: Path, capsys) -> None:
    (source / ".git" / "hooks" / "post-commit").mkdir(parents=True)
    assert sync.install_hooks(source) == 1
    assert "Cannot install hook post-commit" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("argv", "called"),
    [
        (["--install-hooks"], "install_hooks"),
        (["--pull"], "pull_sync"),
        (["--check"], "check_sync"),
        (["--push"], "push_sync"),
        ([], "push_sync"),
    ],
)
def test_main_dispatch(argv: list[str], called: str, source: Path, home: Path, monkeypatch) -> None:
    monkeypatch.setenv("STANDARDS_REPO", str(source))
    seen: list[str] = []
    monkeypatch.setattr(sync, called, lambda *a, **k: seen.append(called) or 7)
    monkeypatch.setattr(sys, "argv", ["standards-sync", *argv])
    assert sync.main() == 7
    assert seen == [called]


@pytest.mark.parametrize(
    "case",
    [
        (["--check", "--push"], "check_sync", "--check and --push together"),
        (["--pull", "--install-hooks"], "install_hooks", "--install-hooks and --pull together"),
        (["--check", "--force"], "check_sync", "--force has no effect without --push or --pull"),
    ],
)
def test_contradictory_options_warn(case, source: Path, home: Path, monkeypatch, capsys) -> None:
    argv, runs, warning = case
    monkeypatch.setenv("STANDARDS_REPO", str(source))
    seen: list[str] = []
    monkeypatch.setattr(sync, runs, lambda *a, **k: seen.append(runs) or 0)
    monkeypatch.setattr(sys, "argv", ["standards-sync", *argv])
    assert sync.main() == 0
    assert seen == [runs]
    err = capsys.readouterr().err
    assert warning in err
    assert "will be an error" in err


def test_main_check_end_to_end(source: Path, home: Path, tmp_path: Path, monkeypatch, capsys) -> None:
    target = tmp_path / "t"
    write_standards(target)
    monkeypatch.setenv("STANDARDS_REPO", str(source))
    monkeypatch.setenv("STANDARDS_TARGETS", str(target))
    monkeypatch.setattr(sys, "argv", ["standards-sync", "--check"])
    assert sync.main() == 0
    assert "All standards are synchronized." in capsys.readouterr().out


# --- unreadable paths are skipped, never fatal --------------------------------


def _raise(*_args: object, **_kwargs: object) -> None:
    raise OSError("unreadable")


def test_unreadable_candidates_are_skipped(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Path, "is_dir", _raise)
    assert sync.find_canonical_source() is None


def test_unresolvable_and_unreadable_targets(home: Path, tmp_path: Path, monkeypatch) -> None:
    def loop(_self: Path, *_args: object, **_kwargs: object) -> Path:
        raise RuntimeError("symlink loop")

    monkeypatch.setattr(Path, "resolve", loop)
    monkeypatch.setattr(Path, "exists", _raise)
    assert sync.get_target_dirs(tmp_path) == []


def test_unreadable_files_are_skipped(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    src, dst = tmp_path / "src", tmp_path / "dst"
    src.write_text("one\n")
    dst.write_text("two\n")
    sync._print_diff(src / "missing", dst, "F", "T")
    monkeypatch.setattr(Path, "open", _raise)
    assert sync.compute_hash(src) == ""
    monkeypatch.setattr(Path, "exists", _raise)
    assert sync.check_target_file(src, dst, "F", "T", quiet=False) is False
    assert sync.check_sync(tmp_path, [("T", tmp_path)]) == 0


def test_without_git_nothing_counts_as_published(source: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sync.shutil, "which", lambda _name: None)
    assert sync.published_blobs(source, "AGENTS.md") == set()


def test_same_file_check_tolerates_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "a").write_text("a")
    monkeypatch.setattr(sync.os.path, "samefile", _raise)
    assert sync.is_same_file(tmp_path / "a", tmp_path / "a") is False


# --- the command-line contract (docs/POLICIES.md, stability) ------------------


def test_cli_options_are_stable() -> None:
    options = {o for a in sync.build_parser()._actions for o in a.option_strings}
    assert options == {"-h", "--help", "--check", "-q", "--quiet", "--push", "--force", "--pull", "--install-hooks"}


def test_check_without_source_exits_zero(home: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(sync, "__file__", str(tmp_path / "bin" / "standards-sync"))
    monkeypatch.setattr(sys, "argv", ["standards-sync", "--check"])
    assert sync.main() == 0
    monkeypatch.setattr(sys, "argv", ["standards-sync", "--push"])
    assert sync.main() == 1
