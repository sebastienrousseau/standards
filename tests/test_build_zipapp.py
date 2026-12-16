# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The single-file command: a reproducible, executable zipapp of the package."""

from __future__ import annotations

import os
import subprocess
import sys
import zipfile
from pathlib import Path

import build_zipapp
import pytest


def test_two_builds_are_byte_identical(tmp_path: Path) -> None:
    first = build_zipapp.build(tmp_path / "a" / "standards-sync", 1_700_000_000)
    second = build_zipapp.build(tmp_path / "b" / "standards-sync", 1_700_000_000)
    assert first.read_bytes() == second.read_bytes()
    assert build_zipapp.build(tmp_path / "c", 1_700_086_400).read_bytes() != first.read_bytes()


def test_the_file_is_an_executable_python_script(tmp_path: Path) -> None:
    out = build_zipapp.build(tmp_path / "standards-sync", 0)
    assert out.read_bytes().startswith(b"#!/usr/bin/env python3\n")
    assert os.stat(out).st_mode & 0o777 == 0o755


def test_the_archive_holds_the_package_with_fixed_metadata(tmp_path: Path) -> None:
    with zipfile.ZipFile(build_zipapp.build(tmp_path / "standards-sync", 0)) as zf:
        infos = zf.infolist()
    names = [i.filename for i in infos]
    assert names[0] == "__main__.py"
    assert names[1:] == sorted(names[1:])
    assert "standards_sync/cli.py" in names
    assert not [n for n in names if "__pycache__" in n]
    assert {i.date_time for i in infos} == {(1980, 1, 1, 0, 0, 0)}
    assert {i.external_attr >> 16 for i in infos} == {0o100644}
    assert {i.compress_type for i in infos} == {zipfile.ZIP_STORED}


def test_the_zipapp_runs_the_command(tmp_path: Path) -> None:
    out = build_zipapp.build(tmp_path / "standards-sync", 0)
    result = subprocess.run([sys.executable, str(out), "--help"], capture_output=True, text=True, check=True)
    assert result.stdout.startswith("usage: standards-sync")


def test_main_writes_where_out_says(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "1700000000")
    assert build_zipapp.main(["--out", str(tmp_path / "x" / "standards-sync")]) == 0
    assert capsys.readouterr().out.strip() == str(tmp_path / "x" / "standards-sync")
    with zipfile.ZipFile(tmp_path / "x" / "standards-sync") as zf:
        assert zf.infolist()[0].date_time == (2023, 11, 14, 22, 13, 20)
