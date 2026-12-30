# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Tests for scripts/check_names.py: the names of AGENTS.md section 18."""

from __future__ import annotations

import subprocess
from pathlib import Path

import check_names
import pytest
from conftest import GIT

THREE_WORDS = "say in at least three words what is true when it passes"


def faults(suffix: str, text: str) -> list[str]:
    """What the checker says about a file, without the place."""
    return [line.split(": ", 1)[1] for line in check_names.report(list(check_names.names_in("f", suffix, text)))]


@pytest.mark.parametrize(
    ("suffix", "text", "functions", "tests"),
    [
        (".py", "def width():\n    async def reads(): ...\ndef test_a_b_c(): ...", ["width", "reads"], ["test_a_b_c"]),
        (".rs", "pub(crate) const fn has() {}\n#[test]\n// why\nfn a_b_c() {}", ["has"], ["a_b_c"]),
        (".swift", "  private static func fits() {}\n@Test func itIsSo() {}", ["fits"], ["itIsSo"]),
        (".go", "func (d *Desk) Take() {}\nfunc TestItIsSo(t *T) {}", ["Take"], ["TestItIsSo"]),
        (".qml", "  function open(a) {}\n  function test_itIsSo() {}", ["open"], ["test_itIsSo"]),
        (
            ".mjs",
            "const cut = (a) => a;\nexport function join() {}\ntest('it is so', f)",
            ["cut", "join"],
            ["it is so"],
        ),
        (".sh", "say() {\nfunction tell() {\n", ["say", "tell"], []),
    ],
)
def test_functions_and_tests_are_found_in_each_language(suffix, text, functions, tests) -> None:
    names = list(check_names.names_in("f", suffix, text))
    assert [name.text for name in names if not name.is_test] == functions
    assert [name.text for name in names if name.is_test] == tests


@pytest.mark.parametrize(
    ("suffix", "text", "said"),
    [
        (".py", "def getName(): ...", ["use the case of the language", 'leave out "get" and name the result']),
        (".rs", "fn make_btn() {}", ['write "btn" as a whole word']),
        (".rs", "fn handle() {}\nfn f() {}", ["say what it returns or does"] * 2),
        (".py", "def test_call(): ...", [THREE_WORDS]),
        (".mjs", "it('should be read', f)", ['leave out "should" and say what happens']),
        (".swift", "func to_text() {}\n@Test func it_is_so() {}", ["use the case of the language"] * 2),
        (".qml", "function test_unplugKeepsAllOutputs() {}\nfunction test_open() {}", [THREE_WORDS]),
        (".qml", "function test_it_is_so() {}\nfunction to_text() {}", ["use the case of the language"] * 2),
    ],
)
def test_each_fault_of_a_name_is_told(suffix, text, said) -> None:
    found = [line.split(": ", 1)[1] for line in faults(suffix, text)]
    assert found == said


def test_a_handler_in_qml_has_the_name_of_its_signal() -> None:
    # QML makes these names from a signal or a property: "_hasLoaded" gives "on_HasLoadedChanged".
    given = "function on_HasLoadedChanged() {}\nfunction onNumLockStateChanged() {}\nfunction only_one() {}"
    assert [name.text for name in check_names.names_in("f", ".qml", given)] == ["only_one"]
    assert [name.text for name in check_names.names_in("f", ".mjs", "function onNumLock() {}")] == ["onNumLock"]


def test_a_test_name_that_occurs_twice_names_the_first_place() -> None:
    names = [check_names.Name(path, 1, "test_it_is_so", True, ".py") for path in ("a.py", "b.py")]
    assert check_names.report(names) == ["b.py:1: test_it_is_so: this test name is already at a.py:1"]


def test_a_function_name_may_occur_twice() -> None:
    names = [check_names.Name(path, 1, "width", False, ".py") for path in ("a.py", "b.py")]
    assert check_names.report(names) == []


def test_names_that_others_ask_for_are_left_alone() -> None:
    python = "def setUp(): ...\ndef do_GET(): ...\ndef __init__(): ...\ndef test_one_input(): ..."
    rust = 'impl fmt::Display for A {\n    fn handle() {}\n}\nextern "C" {\n    fn f();\n}\nfn width() {}'
    assert list(check_names.names_in("f", ".py", python)) == []
    assert [name.text for name in check_names.names_in("f", ".rs", rust)] == ["width"]


def test_an_old_name_marked_as_deprecated_may_stay() -> None:
    text = "#[deprecated]\npub fn get_name() {}\n// Deprecated: call width.\nfn get_width() {}\nfn get_height() {}"
    assert [name.text for name in check_names.names_in("f", ".rs", text)] == ["get_height"]


def test_a_name_may_stay_when_a_comment_says_who_asks_for_it() -> None:
    qml = "// Name asked for by the plugins\nfunction getItems() {}\n// Name asked for by\nfunction getWidth() {}"
    assert [name.text for name in check_names.names_in("f", ".qml", qml)] == ["getWidth"]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "theirs").mkdir()
    (tmp_path / "theirs" / "x.py").write_text("def handle(): ...\n")
    (tmp_path / "tool").write_text("#!/usr/bin/env python3\ndef width(): ...\n")
    (tmp_path / "run").write_text("#!/bin/sh\nsay() {\n:\n}\n")
    (tmp_path / "gone.py").write_text("def handle(): ...\n")
    (tmp_path / "made.go").write_text("// Code generated by a tool.\nfunc GetName() {}\n")
    (tmp_path / "words").write_text("def handle(): ...\n")
    (tmp_path / "perl").write_text("#!/usr/bin/perl\n")
    for command in (["init", "-q"], ["add", "."]):
        subprocess.run([*GIT, *command], cwd=tmp_path, check=True)
    (tmp_path / "gone.py").unlink()
    return tmp_path


def test_only_an_upstream_folder_and_a_generated_file_are_left_out(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert check_names.main([str(repo)]) == 1
    assert capsys.readouterr().out == (
        "theirs/x.py:1: handle: say what it returns or does\nfunctions: 3, tests: 0, faults: 1\n"
    )
    assert check_names.main([str(repo), "--upstream", "theirs/"]) == 0
    assert capsys.readouterr().out == "functions: 2, tests: 0, faults: 0\n"
