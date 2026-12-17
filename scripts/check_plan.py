#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Lint an implementation plan against IMPLEMENTATION-PLAN-TEMPLATE.md.

AGENTS.md section 13 and the template set a plan's shape; this checks it so
that a plan's scores and states rest on a gate rather than on trust. It reads
docs/IMPLEMENTATION-PLAN.md (or the path given) and reports, one per line:

- the title is exactly "<repo> - Plan", <repo> taken from the Baseline field;
- the 14 numbered sections are present, in order, with the template's titles;
- "As of" and "Next review" are ISO dates, the next review is not in the past
  and at most 30 days after "As of";
- no em dash anywhere;
- labels come from the fixed vocabularies (Mark, State, Severity, Provenance);
- the chain holds: every finding names plan items that exist, every open item
  has its detail block and a row in the release map, and every decision an
  item names is in section 2;
- the two scorecards hold whole scores from 0 to 10 (or n/a) and their
  averages are the mean of the scored categories;
- the depth matches `.compliance.yml` criticality (decision D8): incubator
  plans may shorten sections other than 1, 2, 6, 10 and 11 to one line, core
  plans link an ADR for every decision made.

Standard library only, so any repository can run it with `python3`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path
from typing import NamedTuple

SECTIONS = (
    "Status",
    "Decisions",
    "Snapshot",
    "Commercial Lens",
    "Scored Audit",
    "Findings",
    "The Plan",
    "Risks and Trade-offs",
    "Not to Build",
    "Definition of Done",
    "Method and Evidence",
    "Family Members",
    "Sources",
    "Plan History",
)
ENGINEERING = (
    "Architecture and Features",
    "Performance and Resources",
    "Security and Supply Chain",
    "Verification and Reliability",
    "Product, DX and Observability",
)
REPOSITORY = tuple(f"C{n}" for n in range(1, 9))
VOCABULARY = {
    "Mark": ("Kept", "Modified", "Added", "Cut"),
    "State": ("Done", "Partial", "Next", "Open", "Blocked", "Dropped"),
    "Severity": ("Critical", "High", "Medium", "Low"),
    "Provenance": ("Verified", "Read", "Claimed", "Inferred", "Unverified"),
}
REQUIRED_IN_INCUBATOR = (1, 2, 6, 10, 11)
NOT_APPLICABLE = "This section does not apply:"
MAX_REVIEW_DAYS = 30
TOP_SCORE = 10
EM_DASH = "\u2014"
ITEM_ID = re.compile(r"\bP[0-2]\.\d+\b")
DECISION_ID = re.compile(r"\bD\d+\b")
H1 = re.compile(r"^# (.+?)\s*$", re.MULTILINE)
H2 = re.compile(r"^## (\d+)\. (.+?)\s*$", re.MULTILINE)
DETAIL = re.compile(r"^#### (P[0-2]\.\d+)\. ", re.MULTILINE)
BASELINE = re.compile(r"`[^/`\s]+/([^`\s]+)`")
CLOSED = ("Done", "Cut", "Dropped")


class Section(NamedTuple):
    """A numbered level-2 section: its number, title and text."""

    number: int
    title: str
    body: str


class Plan(NamedTuple):
    """A parsed plan: the whole text, the H1, the text before section 1, and the sections."""

    text: str
    title: str
    preamble: str
    sections: list[Section]


def parse(text: str) -> Plan:
    """Split a plan into its title, the text before section 1, and sections."""
    found = H1.search(text)
    title = found.group(1) if found else ""
    heads = list(H2.finditer(text))
    preamble = text[: heads[0].start()] if heads else text
    sections = []
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        sections.append(Section(int(head.group(1)), head.group(2), text[head.end() : end]))
    return Plan(text, title, preamble, sections)


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def tables(text: str) -> list[list[dict[str, str]]]:
    """Every pipe table in `text`, as rows keyed by the header cells."""
    found: list[list[dict[str, str]]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
            header = _cells(lines[i])
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(dict(zip(header, _cells(lines[i]))))
                i += 1
            found.append(rows)
        else:
            i += 1
    return found


def section(plan: Plan, number: int) -> str:
    """The body of section `number`, or an empty string."""
    return next((s.body for s in plan.sections if s.number == number), "")


def fields(plan: Plan) -> dict[str, str]:
    """The Field and Value table at the top of the plan."""
    for rows in tables(plan.preamble):
        if rows and "Field" in rows[0]:
            return {row["Field"]: row.get("Value", "") for row in rows}
    return {}


def title_errors(plan: Plan, repo: str | None) -> list[str]:
    """The H1 is exactly "<repo> - Plan"."""
    if repo is None:
        found = BASELINE.search(fields(plan).get("Baseline", ""))
        repo = found.group(1) if found else None
    if repo is None:
        return ["the Baseline field does not name `owner/repo`"]
    expected = f"{repo} - Plan"
    return [] if plan.title == expected else [f"title is {plan.title!r}, expected {expected!r}"]


def section_errors(plan: Plan) -> list[str]:
    """The 14 sections, numbered from 1, with the template's titles."""
    actual = [(s.number, s.title) for s in plan.sections]
    expected = list(enumerate(SECTIONS, start=1))
    if actual == expected:
        return []
    return [f"sections are {actual}, expected {expected}"]


def _date(value: str) -> dt.date | None:
    try:
        return dt.date.fromisoformat(value.strip())
    except ValueError:
        return None


def date_errors(plan: Plan, today: dt.date) -> list[str]:
    """As of and Next review are ISO dates; the review is due, not overdue."""
    values = fields(plan)
    as_of, review = _date(values.get("As of", "")), _date(values.get("Next review", ""))
    if as_of is None or review is None:
        return ["As of and Next review must both be ISO dates (YYYY-MM-DD)"]
    errors = []
    if review < today:
        errors.append(f"Next review {review} is in the past")
    if (review - as_of).days > MAX_REVIEW_DAYS:
        errors.append(f"Next review {review} is more than {MAX_REVIEW_DAYS} days after As of {as_of}")
    if as_of > today:
        errors.append(f"As of {as_of} is in the future")
    return errors


def dash_errors(plan: Plan) -> list[str]:
    """No em dash anywhere (AGENTS.md section 4 and the template's tone)."""
    lines = [n for n, line in enumerate(plan.text.splitlines(), start=1) if EM_DASH in line]
    return [f"line {n}: em dash" for n in lines]


def _label_error(column: str, cell: str) -> str | None:
    words = VOCABULARY[column]
    first = re.split(r"[\s(,]", cell.strip(), maxsplit=1)[0] if cell.strip() else ""
    return None if first in words else f"{column} {cell!r} is not one of {', '.join(words)}"


def vocabulary_errors(plan: Plan) -> list[str]:
    """Every Mark, State, Severity and Provenance cell uses a fixed label."""
    errors = []
    for rows in tables(plan.text):
        for row in rows:
            for column in VOCABULARY.keys() & row.keys():
                error = _label_error(column, row[column])
                if error:
                    errors.append(error)
    return errors


def items(plan: Plan) -> dict[str, str]:
    """Plan items of section 7, by ID, with their state."""
    found = {}
    for rows in tables(section(plan, 7)):
        for row in rows:
            match = ITEM_ID.match(row.get("Item", ""))
            if match and "State" in row:
                found[match.group(0)] = row["State"].split()[0] if row["State"] else ""
    return found


def finding_errors(plan: Plan, known: dict[str, str]) -> list[str]:
    """Every finding names plan items that exist (or a wrong premise)."""
    errors = []
    for rows in tables(section(plan, 6)):
        for row in rows:
            if "Fixed By" not in row:
                continue
            named = ITEM_ID.findall(row["Fixed By"])
            missing = [item for item in named if item not in known]
            if missing:
                errors.append(f"{row.get('ID', '?')}: fixed by unknown item {', '.join(missing)}")
            elif not named and "wrong premise" not in row["Fixed By"]:
                errors.append(f"{row.get('ID', '?')}: names no plan item")
    return errors


def _release_map(body: str) -> str:
    start = body.find("### Release Map")
    return body[start:] if start >= 0 else ""


def item_errors(plan: Plan, known: dict[str, str]) -> list[str]:
    """Every open item has its detail block and a row in the release map."""
    body = section(plan, 7)
    details = set(DETAIL.findall(body))
    mapped = set(ITEM_ID.findall(_release_map(body)))
    errors = []
    for item, state in known.items():
        if state in CLOSED:
            continue
        if item not in details:
            errors.append(f"{item} ({state}) has no detail block")
        if item not in mapped:
            errors.append(f"{item} ({state}) is not in the release map")
    return errors


def decision_errors(plan: Plan) -> list[str]:
    """Every decision named in section 7 is listed in section 2."""
    listed = set(DECISION_ID.findall(section(plan, 2)))
    named = set(DECISION_ID.findall(section(plan, 7)))
    return [f"{d} is named in section 7 but not listed in section 2" for d in sorted(named - listed)]


def _score(value: str) -> int | str | None:
    """A whole score from 0 to 10, None for n/a, or the bad value itself."""
    value = value.strip().strip("*")
    if value == "n/a":
        return None
    value = value.split("/")[0]
    return int(value) if value.isdigit() and int(value) <= TOP_SCORE else value


def _validity(rows: list[dict[str, str]], column: str) -> list[str]:
    scores = [_score(row[column]) for row in rows]
    bad = [s for s in scores if isinstance(s, str)]
    if bad:
        return [f"scores must be whole numbers from 0 to 10 or n/a, found {bad}"]
    scored = [s for s in scores if isinstance(s, int)]
    return [] if scored else ["no category is scored"]


def _mean_error(body: list[dict[str, str]], average: dict[str, str], column: str) -> list[str]:
    scored = [s for s in (_score(row[column]) for row in body) if isinstance(s, int)]
    expected = f"{sum(scored) / len(scored):.1f}"
    shown = average[column].strip().strip("*")
    return [] if shown == expected else [f"average shown {shown}, mean of the scores is {expected}"]


def _split_average(rows: list[dict[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    is_average = ["Average" in " ".join(row.values()) for row in rows]
    body = [row for row, avg in zip(rows, is_average) if not avg]
    return body, [row for row, avg in zip(rows, is_average) if avg]


def scorecard_errors(rows: list[dict[str, str]], key: str, names: tuple[str, ...], column: str) -> list[str]:
    """Categories in order, valid scores, and an average that is their mean."""
    body, average = _split_average(rows)
    got = tuple(row.get(key, "") for row in body)
    if got != names:
        return [f"scorecard categories are {got}, expected {names}"]
    errors = _validity(body, column)
    if not errors and not average:
        errors = ["scorecard has no Average row"]
    return errors or _mean_error(body, average[0], column)


def score_errors(plan: Plan) -> list[str]:
    """The header's Engineering Scorecard and section 5's Repository Standard."""
    errors = []
    header = [rows for rows in tables(plan.preamble) if rows and "Category" in rows[0]]
    if not header:
        errors.append("the header has no Engineering Scorecard table")
    else:
        errors += scorecard_errors(header[0], "Category", ENGINEERING, "Score")
    repository = [rows for rows in tables(section(plan, 5)) if rows and rows[0].get("#") == "C1"]
    if not repository:
        errors.append("section 5 has no Repository Standard table")
    else:
        errors += scorecard_errors(repository[0], "#", REPOSITORY, "Score")
    return errors


def criticality(path: Path) -> str:
    """The `criticality` of a .compliance.yml; `standard` when unset."""
    if not path.is_file():
        return "standard"
    found = re.search(r"^criticality:\s*(\w+)", path.read_text(encoding="utf-8"), re.MULTILINE)
    return found.group(1) if found else "standard"


def _short(body: str) -> bool:
    lines = [line for line in body.splitlines() if line.strip() and not line.lstrip().startswith("<!--")]
    return len(lines) <= 1


def _short_error(s: Section, level: str) -> str | None:
    if not _short(s.body):
        return None
    if level == "incubator":
        required = s.number in REQUIRED_IN_INCUBATOR
        return f"section {s.number} is required in full, even for an incubator" if required else None
    if NOT_APPLICABLE in s.body:
        return None
    return f"section {s.number} has one line; a {level} plan writes every section"


def adr_errors(plan: Plan) -> list[str]:
    """A core plan links an ADR for every decision made."""
    made = section(plan, 2).split("### Made", 1)[-1]
    return [
        f"{row.get('ID', '?')}: a core plan links an ADR"
        for rows in tables(made)
        for row in rows
        if "docs/adr/" not in " ".join(row.values())
    ]


def depth_errors(plan: Plan, level: str) -> list[str]:
    """Required depth by criticality (decision D8)."""
    errors = [error for error in (_short_error(s, level) for s in plan.sections) if error]
    return errors + (adr_errors(plan) if level == "core" else [])


def check(text: str, today: dt.date, level: str = "standard", repo: str | None = None) -> list[str]:
    """Every error in a plan, in the order the checks run."""
    plan = parse(text)
    known = items(plan)
    return [
        *title_errors(plan, repo),
        *section_errors(plan),
        *date_errors(plan, today),
        *dash_errors(plan),
        *vocabulary_errors(plan),
        *finding_errors(plan, known),
        *item_errors(plan, known),
        *decision_errors(plan),
        *score_errors(plan),
        *depth_errors(plan, level),
    ]


def build_parser() -> argparse.ArgumentParser:
    """The command line: the plan's path and what to check it against."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("plan", nargs="?", default="docs/IMPLEMENTATION-PLAN.md", type=Path)
    parser.add_argument("--repo", help="the lead repository's name (default: from the Baseline field)")
    parser.add_argument("--compliance", type=Path, default=Path(".compliance.yml"), help="where criticality is read")
    parser.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(), help="the date checked")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Check one plan; exit 1 on any error."""
    args = build_parser().parse_args(argv)
    if not args.plan.is_file():
        print(f"plan: {args.plan} not found")
        return 1
    errors = check(args.plan.read_text(encoding="utf-8"), args.today, criticality(args.compliance), args.repo)
    for error in errors:
        print(f"plan: {args.plan}: {error}")
    if not errors:
        print(f"plan: {args.plan} follows the template")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
