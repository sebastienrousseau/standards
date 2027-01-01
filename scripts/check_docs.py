#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Checks that keep the standards and this repository's documents consistent.

With no argument it checks the repository: the README keeps the heading order
of README-TEMPLATE.md with no unresolved {{TOKEN}} (AGENTS.md section 7.3),
the GitHub PR template is the canonical PR-TEMPLATE.md, the version carriers
agree, and no document asks `gh` for a release `title` field, which it does
not have. With `--site DIR` it checks a built manual instead: every page
carries the author link of AGENTS.md section 7.1.2.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from standards_sync import STANDARD_FILES

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "standards"
AUTHOR_LINK = '<a href="https://sebastienrousseau.com/" rel="author">Sebastien Rousseau</a>'
HEADING = re.compile(r"^## (.+?)\s*$", re.MULTILINE)
TOKEN = re.compile(r"\{\{[A-Z0-9_]+\}\}")
GH_TITLE_FIELD = re.compile(r"gh release view[^`\n]*--json[^`\n]*\btitle\b")
NUMBERS = ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")
STANDARD_COUNT = re.compile(
    r"\b(" + "|".join(NUMBERS) + r") (?:canonical |Markdown |standard )?(?:standards|files)\b", re.IGNORECASE
)
# Rules AGENTS.md must keep stating: (section heading prefix, rule, phrases).
RULES = (
    ("## 1.", "1.6 names the ways a check is weakened", ("skipped or deleted", "lowered", "commented out")),
    ("## 2.", "2 requires proof before blaming existing code", ("the commit that introduced it",)),
    ("## 6.", "6.2 takes the minimum Rust version from Debian Stable", ("`rustc` of the current Debian Stable",)),
    ("## 6.", "6.2 has CI prove the minimum Rust version", ("cargo test --locked", "CI proves it")),
    ("## 6.", "6.3 forbids unsafe Rust code in every crate root", ("#![forbid(unsafe_code)]", "**Every root.**")),
    ("## 6.", "6.3 asks for documentation in every crate root", ("#![warn(missing_docs)]",)),
    ("## 6.", "6.4 asks for a manual page for every program", ("### 6.4 Every program has a manual page",)),
    ("## 6.", "6.4 holds the page to the program", ("runs the program with `--help` and fails", "**Generated.**")),
    ("## 9.", "9 requires the introducing commit", ("the commit that introduced it",)),
    ("## 10.", "10.9 says what a recorded lesson carries", ("the human's reason", "two repositories or sessions")),
    ("## 10.", "10.1 names each session after its repository", ("tmux new-session -A -s", "/rename")),
    ("## 10.", "10.1.1 names a session's tool, then its repository", ("`MASTER-pain001`", "At most 24 characters")),
    ("## 10.", "10.1.1 has scripts give tmux the exact name", ('`-t "=NAME:"`',)),
    ("## 4.", "4 has one approval for a batch of signatures", ("never once for each commit",)),
    ("## 4.", "4 keeps the signing key protected", ("no signing switched\n    off",)),
    ("## 17.", "17.1 has text at 7:1 in light and in dark", ("**Text is at 7:1 or more**", "in light and in dark")),
    ("## 17.", "17.1 gives a colour one meaning", ("**One colour has one meaning.**",)),
    ("## 17.", "17.1 never leaves a colour alone", ("**Colour is never alone.**",)),
    ("## 10.", "10.2 has every agent load AGENTS.md", ("@AGENTS.md", "instructionFiles")),
    ("## 10.", "10.2 has hooks enforce the policy", ("dot cli hook install",)),
    ("## 10.", "10.2 holds every agent to one gate", ("Assisted-by: <agent>:<model>",)),
    ("## 10.", "10.2 keeps the agent parity table", ("| Agent | Reads |",)),
    ("## 10.", "10.3 has every question asked with a form", ("The form is the only way to ask", "AskUserQuestion")),
    ("## 10.", "10.3 puts the recommended answer first", ('"(Recommended)"',)),
    ("## 10.", "10.3 takes no answer for no approval", ("No answer is not a yes",)),
    ("## 10.", "10.4 has an agent look before a heavy job", ("Look before starting", "memory_pressure")),
    ("## 10.", "10.4 takes the limit from the computer", ("The limit follows from the computer", "Graphics chip")),
    ("## 10.", "10.4 leaves the work of other sessions alone", ("Never stop the work of another session",)),
    ("## 17.", "17 starts from the person", ("Start from the person, then work back",)),
    ("## 17.", "17 names every state to test", ("Upgraded", "Interrupted", "Offline", "Unattended", "Refused")),
    ("## 17.", "17 has a person look at the result", ("Look at it", "light and dark")),
    ("## 17.", "17 lets nothing fail in silence", ("Nothing fails in silence",)),
    ("## 17.", "17 repairs the process with the fault", ("why did no check",)),
    ("## 17.", "17 holds a release with a known fault", ("The bar holds the date",)),
    ("## 18.", "18 has the form of a function say what it does", ("The form says what it does",)),
    ("## 18.", "18 makes a test name a statement", ("a statement that is true or false", "Unique in the repository")),
    ("## 18.", "18 keeps the names that others gave or call", ("What somebody else has named", "marked as deprecated")),
    ("## 19.", "19 has the software decide", ("The software decides",)),
    ("## 19.", "19 wants a design that needs no manual", ("Design is how it works", "Say no")),
    (
        "## 19.",
        "19 reviews in three answers",
        ("What is in the way", "What to cut", "The detail that makes it"),
    ),
    (
        "## 19.",
        "19 keeps nothing from the person",
        ("Simple never means that something", "lifts no other rule"),
    ),
)
COUNTED_DOCS = ("README.md", "SECURITY.md", "ROADMAP.md", "docs/ARCHITECTURE.md", "docs/ASSURANCE.md")


def _read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def readme_errors() -> list[str]:
    """The README's level-2 headings must be the template's, in order."""
    expected = [h.replace("{{PROJECT_NAME}}", PROJECT) for h in HEADING.findall(_read("README-TEMPLATE.md"))]
    readme = _read("README.md")
    actual = HEADING.findall(readme)
    errors = []
    if actual != expected:
        errors.append(f"README.md headings {actual} differ from README-TEMPLATE.md {expected}")
    errors += [f"README.md: unresolved template token {t}" for t in sorted(set(TOKEN.findall(readme)))]
    return errors


def template_errors() -> list[str]:
    """GitHub's PR template is a copy of the canonical one (make templates)."""
    if _read(".github/pull_request_template.md") != _read("PR-TEMPLATE.md"):
        return [".github/pull_request_template.md differs from PR-TEMPLATE.md; run make templates"]
    return []


def version_errors() -> list[str]:
    """pyproject.toml, CITATION.cff and the newest CHANGELOG section agree."""
    versions = {
        "pyproject.toml": re.search(r'(?m)^version = "([^"]+)"', _read("pyproject.toml")),
        "CITATION.cff": re.search(r"(?m)^version: (\S+)", _read("CITATION.cff")),
        "CHANGELOG.md": re.search(r"(?m)^## \[(\d[^\]]*)\]", _read("CHANGELOG.md")),
    }
    found = {name: m.group(1) if m else None for name, m in versions.items()}
    if len(set(found.values())) != 1:
        return [f"version carriers disagree: {found}"]
    return []


def gh_field_errors() -> list[str]:
    """`gh release view --json` has a `name` field for the title, not `title`."""
    errors = []
    for path in sorted(ROOT.glob("*.md")) + sorted((ROOT / "docs").rglob("*.md")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if GH_TITLE_FIELD.search(line):
                errors.append(f"{path.relative_to(ROOT)}:{number}: gh has no `title` field; use `name`")
    return errors


def _section(text: str, prefix: str) -> str:
    """The text of the level-2 section whose heading starts with prefix."""
    match = re.search(rf"(?ms)^{re.escape(prefix)}.*?(?=^## |\Z)", text)
    return match.group(0) if match else ""


def rule_errors() -> list[str]:
    """AGENTS.md still states each rule in RULES, in its section."""
    agents = _read("AGENTS.md")
    errors = []
    for prefix, rule, phrases in RULES:
        section = _section(agents, prefix)
        missing = [p for p in phrases if p not in section]
        if missing:
            errors.append(f"AGENTS.md: {rule}; missing {missing}")
    return errors


def count_errors() -> list[str]:
    """A count of the standard files names as many as standards-sync carries."""
    want = NUMBERS[len(STANDARD_FILES) - 2]
    errors = []
    for name in COUNTED_DOCS:
        for number, line in enumerate(_read(name).splitlines(), 1):
            for match in STANDARD_COUNT.finditer(line):
                if match.group(1).lower() != want:
                    errors.append(f"{name}:{number}: '{match.group(0)}'; there are {want} standard files")
    return errors


def site_errors(site: Path) -> list[str]:
    """Every built page carries the author link."""
    pages = sorted(site.rglob("*.html"))
    if not pages:
        return [f"{site}: no pages built"]
    return [f"{p.relative_to(site)}: no author link" for p in pages if AUTHOR_LINK not in p.read_text(encoding="utf-8")]


def main(argv: list[str] | None = None) -> int:
    """Run the repository checks, or the site check with --site; print each failure."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--site", type=Path, help="check a built manual instead of the repository")
    args = parser.parse_args(argv)
    if args.site:
        errors = site_errors(args.site)
    else:
        checks = (readme_errors, template_errors, version_errors, gh_field_errors, count_errors, rule_errors)
        errors = [error for check in checks for error in check()]
    for error in errors:
        print(error)
    if not errors:
        print("docs: consistent")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
