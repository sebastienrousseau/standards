# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The documentation consistency checks, on a throwaway copy of the files."""

from __future__ import annotations

import shutil
from pathlib import Path

import check_docs
import pytest

FILES = (
    "README.md",
    "README-TEMPLATE.md",
    "PR-TEMPLATE.md",
    "pyproject.toml",
    "CITATION.cff",
    "CHANGELOG.md",
    "SECURITY.md",
    "ROADMAP.md",
    "AGENTS.md",
)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = Path(check_docs.__file__).resolve().parents[1]
    for name in FILES:
        shutil.copy(root / name, tmp_path / name)
    (tmp_path / ".github").mkdir()
    shutil.copy(root / ".github" / "pull_request_template.md", tmp_path / ".github")
    (tmp_path / "docs").mkdir()
    for name in ("ARCHITECTURE.md", "ASSURANCE.md"):
        shutil.copy(root / "docs" / name, tmp_path / "docs" / name)
    monkeypatch.setattr(check_docs, "ROOT", tmp_path)
    return tmp_path


def test_the_repository_is_consistent() -> None:
    assert check_docs.main([]) == 0


def test_the_readme_keeps_the_heading_order_and_no_token(repo: Path) -> None:
    readme = repo / "README.md"
    readme.write_text(readme.read_text().replace("## Install", "## Installing") + "\n{{LOGO_URL}}\n")
    errors = check_docs.readme_errors()
    assert "differ from README-TEMPLATE.md" in errors[0]
    assert errors[1] == "README.md: unresolved template token {{LOGO_URL}}"


def test_the_pr_template_is_an_exact_copy(repo: Path) -> None:
    (repo / ".github" / "pull_request_template.md").write_text("stale\n")
    assert check_docs.template_errors() == [
        ".github/pull_request_template.md differs from PR-TEMPLATE.md; run make templates"
    ]


def test_the_version_carriers_must_agree(repo: Path) -> None:
    citation = repo / "CITATION.cff"
    citation.write_text(citation.read_text().replace("version: ", "version: 9"))
    assert "version carriers disagree" in check_docs.version_errors()[0]


def test_a_gh_title_field_is_reported(repo: Path) -> None:
    (repo / "docs" / "x.md").write_text(
        "ok `gh release view v1 --json name,body`\nbad `gh release view v1 --json title,body`\n"
    )
    assert check_docs.gh_field_errors() == ["docs/x.md:2: gh has no `title` field; use `name`"]


def test_every_page_needs_the_author_link(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert check_docs.site_errors(tmp_path) == [f"{tmp_path}: no pages built"]
    (tmp_path / "a.html").write_text(check_docs.AUTHOR_LINK)
    (tmp_path / "b.html").write_text("no link")
    assert check_docs.main(["--site", str(tmp_path)]) == 1
    assert capsys.readouterr().out == "b.html: no author link\n"


def test_a_wrong_count_of_standards_is_reported(repo: Path) -> None:
    assert check_docs.count_errors() == []
    security = repo / "SECURITY.md"
    security.write_text(security.read_text() + "\nIt copies the six standard files.\n")
    errors = check_docs.count_errors()
    assert len(errors) == 1
    assert "SECURITY.md:" in errors[0]
    assert "'six standard files'; there are nine standard files" in errors[0]


def test_a_lost_rule_is_reported_by_name(repo: Path) -> None:
    assert check_docs.rule_errors() == []
    agents = repo / "AGENTS.md"
    agents.write_text(agents.read_text().replace("commented out", "removed").replace("the human's reason", "a reason"))
    errors = check_docs.rule_errors()
    assert len(errors) == 2
    assert "1.6 names the ways a check is weakened; missing ['commented out']" in errors[0]
    assert '10.9 says what a recorded lesson carries; missing ["the human\'s reason"]' in errors[1]


def test_a_lost_minimum_rust_version_is_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    text = text.replace("`rustc` of the current Debian Stable", "newest `rustc`")
    agents.write_text(text.replace("CI proves it", "It should work"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 6.2 takes the minimum Rust version from Debian Stable",
        "AGENTS.md: 6.2 has CI prove the minimum Rust version",
    ]


def test_a_lost_line_of_the_crate_roots_is_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    text = text.replace("#![forbid(unsafe_code)]", "#![deny(unsafe_code)]")
    agents.write_text(text.replace("#![warn(missing_docs)]", "#![allow(missing_docs)]"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 6.3 forbids unsafe Rust code in every crate root",
        "AGENTS.md: 6.3 asks for documentation in every crate root",
    ]


def test_a_lost_rule_of_the_manual_pages_is_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    text = text.replace("### 6.4 Every program has a manual page", "### 6.4 Some programs have one")
    agents.write_text(text.replace("**Generated.**", "**Written.**"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 6.4 asks for a manual page for every program",
        "AGENTS.md: 6.4 holds the page to the program",
    ]


def test_lost_session_rules_are_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    agents.write_text(text.replace("tmux new-session -A -s", "tmux new").replace("| Agent | Reads |", "| Tool |"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 10.1 names each session after its repository",
        "AGENTS.md: 10.2 keeps the agent parity table",
    ]


def test_a_lost_grammar_of_the_session_names_is_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    agents.write_text(text.replace("At most 24 characters", "Short").replace('`-t "=NAME:"`', "`-t NAME`"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 10.1.1 names a session's tool, then its repository",
        "AGENTS.md: 10.1.1 has scripts give tmux the exact name",
    ]


def test_a_lost_rule_of_the_signatures_is_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    text = text.replace("never once for each commit", "sometimes")
    agents.write_text(text.replace("no signing switched\n    off", "be careful"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 4 has one approval for a batch of signatures",
        "AGENTS.md: 4 keeps the signing key protected",
    ]


def test_a_lost_rule_of_the_colours_is_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    text = text.replace("**Text is at 7:1 or more**", "Text")
    agents.write_text(text.replace("**Colour is never alone.**", "Colour."))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 17.1 has text at 7:1 in light and in dark",
        "AGENTS.md: 17.1 never leaves a colour alone",
    ]


def test_lost_question_rules_are_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    agents.write_text(text.replace("The form is the only way", "A form is one way").replace("No answer is not", "x"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 10.3 has every question asked with a form",
        "AGENTS.md: 10.3 takes no answer for no approval",
    ]


def test_lost_limits_on_parallel_work_are_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    text = text.replace("The limit follows from the computer", "Many jobs")
    agents.write_text(text.replace("Never stop the work", "Stop it"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 10.4 takes the limit from the computer",
        "AGENTS.md: 10.4 leaves the work of other sessions alone",
    ]


def test_lost_quality_rules_are_reported(repo: Path) -> None:
    agents = repo / "AGENTS.md"
    text = agents.read_text()
    agents.write_text(text.replace("| Upgraded |", "| Old |").replace("The bar holds the date", "The date holds"))
    errors = check_docs.rule_errors()
    assert [e.split(";")[0] for e in errors] == [
        "AGENTS.md: 17 names every state to test",
        "AGENTS.md: 17 holds a release with a known fault",
    ]
