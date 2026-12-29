# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The implementation plan linter, on a minimal plan that follows the template."""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_plan

TODAY = dt.date(2026, 12, 16)
ROOT = Path(__file__).resolve().parents[1]

HEADER = """# demo - Plan

**The finding.**

| Field | Value |
| --- | --- |
| Status | Draft |
| As of | 2026-12-16 |
| Baseline | `owner/demo` at `abc1234`, release v0.0.1 |
| Next review | 2027-01-15 |

| Category | Score | Gap to 10 |
| --- | --- | --- |
| Architecture and Features | 9 | 1 |
| Performance and Resources | n/a | |
| Security and Supply Chain | 9 | 1 |
| Verification and Reliability | 10 | 0 |
| Product, DX and Observability | 9 | 1 |
| **Average** | **9.2** | |

"""

BODIES = {
    2: "| ID | Question |\n| --- | --- |\n| D1 | Which? |\n\n### Made\n\n"
    "| ID | Decision |\n| --- | --- |\n| D2 | That, [ADR](docs/adr/0001.md) |\n",
    5: "| # | Category | Score |\n| --- | --- | --- |\n"
    + "".join(f"| C{n} | Name | 9 |\n" for n in range(1, 9))
    + "| | **Average** | **9.0** |\n",
    6: "| ID | Severity | Finding | Provenance | Fixed By |\n| --- | --- | --- | --- | --- |\n"
    "| F1 | High | A gap | Verified | P0.1 |\n| F2 | Low | Old reading | Read | None (wrong premise) |\n",
    7: "| Item | Mark | State | Change |\n| --- | --- | --- | --- |\n"
    "| P0.1 Fix it | Added | Next | Blocked by D1 |\n| P0.2 Old | Kept | Done | Shipped |\n\n"
    "### Item Detail\n\n#### P0.1. Fix it\n\n- **Problem:** F1.\n\n"
    "### Release Map\n\n| Release | Items |\n| --- | --- |\n| 0.0.2 | P0.1 |\n",
}


def plan_text(bodies: dict[int, str] | None = None) -> str:
    chosen = {**BODIES, **(bodies or {})}
    parts = [HEADER]
    for number, title in enumerate(check_plan.SECTIONS, start=1):
        body = chosen.get(number, f"Text for {title}.\n\nMore text.\n")
        parts.append(f"## {number}. {title}\n\n{body}\n")
    return "".join(parts)


def test_a_plan_that_follows_the_template_passes() -> None:
    assert check_plan.check(plan_text(), TODAY) == []


def test_the_title_must_name_the_baseline_repository() -> None:
    text = plan_text().replace("# demo - Plan", "# Demo Implementation Plan")
    assert check_plan.check(text, TODAY) == ["title is 'Demo Implementation Plan', expected 'demo - Plan'"]


def test_a_title_needs_a_baseline_or_a_repo() -> None:
    text = plan_text().replace("`owner/demo`", "demo")
    assert check_plan.title_errors(check_plan.parse(text), None) == ["the Baseline field does not name `owner/repo`"]
    assert check_plan.title_errors(check_plan.parse(text), "demo") == []


def test_a_missing_section_is_reported() -> None:
    text = plan_text().replace("## 9. Not to Build", "## 9. Out of Scope")
    assert any(error.startswith("sections are") for error in check_plan.check(text, TODAY))


def test_dates_are_checked() -> None:
    assert check_plan.check(plan_text(), dt.date(2027, 1, 16)) == ["Next review 2027-01-15 is in the past"]
    late = plan_text().replace("| Next review | 2027-01-15 |", "| Next review | 2027-02-15 |")
    assert check_plan.date_errors(check_plan.parse(late), TODAY) == [
        "Next review 2027-02-15 is more than 30 days after As of 2026-12-16"
    ]
    future = plan_text().replace("| As of | 2026-12-16 |", "| As of | 2026-12-20 |")
    assert check_plan.date_errors(check_plan.parse(future), TODAY) == ["As of 2026-12-20 is in the future"]
    bad = plan_text().replace("2026-12-16 |", "16 Dec 2026 |")
    assert check_plan.date_errors(check_plan.parse(bad), TODAY) == [
        "As of and Next review must both be ISO dates (YYYY-MM-DD)"
    ]


def test_an_em_dash_is_reported_with_its_line() -> None:
    text = plan_text().replace("**The finding.**", "**The finding \u2014 here.**")
    assert check_plan.check(text, TODAY) == ["line 3: em dash"]


def test_labels_come_from_the_fixed_vocabularies() -> None:
    text = plan_text({7: BODIES[7].replace("| Added | Next |", "| New | Soon |")})
    errors = check_plan.check(text, TODAY)
    assert "Mark 'New' is not one of Kept, Modified, Added, Cut" in errors
    assert "State 'Soon' is not one of Done, Partial, Next, Open, Blocked, Dropped" in errors


def test_a_finding_must_name_an_item_that_exists() -> None:
    text = plan_text({6: BODIES[6].replace("| P0.1 |", "| P0.9 |")})
    assert check_plan.check(text, TODAY) == ["F1: fixed by unknown item P0.9"]
    orphan = plan_text({6: BODIES[6].replace("| P0.1 |", "| later |")})
    assert check_plan.check(orphan, TODAY) == ["F1: names no plan item"]


def test_an_open_item_needs_a_detail_block_and_a_release() -> None:
    body = BODIES[7].replace("#### P0.1. Fix it", "#### Fix it").replace("| 0.0.2 | P0.1 |", "| 0.0.2 | none |")
    assert check_plan.check(plan_text({7: body}), TODAY) == [
        "P0.1 (Next) has no detail block",
        "P0.1 (Next) is not in the release map",
    ]


def test_a_decision_named_in_the_plan_must_be_listed() -> None:
    text = plan_text({7: BODIES[7].replace("Blocked by D1", "Blocked by D7")})
    assert check_plan.check(text, TODAY) == ["D7 is named in section 7 but not listed in section 2"]


def test_scores_and_averages_are_checked() -> None:
    wrong_mean = plan_text().replace("**9.2**", "**9.5**")
    assert check_plan.check(wrong_mean, TODAY) == ["average shown 9.5, mean of the scores is 9.2"]
    too_high = plan_text().replace("| Verification and Reliability | 10 |", "| Verification and Reliability | 11 |")
    assert check_plan.check(too_high, TODAY) == ["scores must be whole numbers from 0 to 10 or n/a, found ['11']"]
    renamed = plan_text().replace("| Performance and Resources |", "| Speed |")
    assert check_plan.check(renamed, TODAY)[0].startswith("scorecard categories are")
    no_average = plan_text({5: BODIES[5].replace("| | **Average** | **9.0** |\n", "")})
    assert check_plan.check(no_average, TODAY) == ["scorecard has no Average row"]
    unscored = plan_text({5: BODIES[5].replace("| 9 |", "| n/a |")})
    assert check_plan.check(unscored, TODAY) == ["no category is scored"]


def test_a_plan_needs_its_field_table() -> None:
    text = plan_text().replace("| Field | Value |", "| Key | Value |")
    assert check_plan.check(text, TODAY)[:2] == [
        "the Baseline field does not name `owner/repo`",
        "As of and Next review must both be ISO dates (YYYY-MM-DD)",
    ]


def test_tables_without_a_fixed_by_column_are_not_findings() -> None:
    text = plan_text({6: BODIES[6] + "\n| Note | Value |\n| --- | --- |\n| a | b |\n"})
    assert check_plan.check(text, TODAY) == []


def test_missing_scorecards_are_reported() -> None:
    plan = check_plan.parse(plan_text({5: "Not scored.\n\nYet.\n"}).replace("| Category |", "| Area |"))
    assert check_plan.score_errors(plan) == [
        "the header has no Engineering Scorecard table",
        "section 5 has no Repository Standard table",
    ]


def test_depth_follows_criticality() -> None:
    short = plan_text({3: "Short.\n", 6: "Short.\n"})
    assert check_plan.check(short, TODAY, "incubator") == ["section 6 is required in full, even for an incubator"]
    assert check_plan.check(short, TODAY, "standard") == [
        "section 3 has one line; a standard plan writes every section",
        "section 6 has one line; a standard plan writes every section",
    ]
    not_applicable = plan_text({3: "This section does not apply: no code.\n"})
    assert check_plan.check(not_applicable, TODAY, "standard") == []


def test_a_core_plan_links_an_adr_for_every_decision_made() -> None:
    assert check_plan.check(plan_text(), TODAY, "core") == []
    text = plan_text({2: BODIES[2].replace(", [ADR](docs/adr/0001.md)", "")})
    assert check_plan.check(text, TODAY, "core") == ["D2: a core plan links an ADR"]


def test_criticality_is_read_from_compliance_yml(tmp_path: Path) -> None:
    assert check_plan.criticality(tmp_path / "missing.yml") == "standard"
    path = tmp_path / ".compliance.yml"
    path.write_text("tier: L1\ncriticality: incubator\n", encoding="utf-8")
    assert check_plan.criticality(path) == "incubator"
    path.write_text("tier: L1\n", encoding="utf-8")
    assert check_plan.criticality(path) == "standard"


def test_the_command_line_fails_a_missing_or_wrong_plan(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    plan = tmp_path / "plan.md"
    assert check_plan.main([str(plan)]) == 1
    plan.write_text(plan_text(), encoding="utf-8")
    assert check_plan.main([str(plan), "--today", "2026-12-16", "--compliance", str(tmp_path / "none")]) == 0
    plan.write_text(plan_text().replace("**9.2**", "**1.0**"), encoding="utf-8")
    assert check_plan.main([str(plan), "--today", "2026-12-16", "--repo", "demo"]) == 1
    out = capsys.readouterr().out
    assert "not found" in out
    assert "follows the template" in out
    assert "average shown 1.0" in out


def test_this_repository_plan_follows_the_template() -> None:
    plan = ROOT / "docs" / "IMPLEMENTATION-PLAN.md"
    errors = check_plan.check(plan.read_text(encoding="utf-8"), dt.date.today(), "standard")
    assert errors == []
