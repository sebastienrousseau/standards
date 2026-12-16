# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The time and memory budgets: the fixture, the measurement and the verdict."""

from __future__ import annotations

import sys
from pathlib import Path

import bench
import pytest


def test_the_fixture_has_one_target_in_step_and_one_drifted(tmp_path: Path) -> None:
    env = bench.fixture(tmp_path)
    in_step, drifted = (Path(p) for p in env["STANDARDS_TARGETS"].split(bench.os.pathsep))
    assert (tmp_path / "standards" / ".git").is_dir()
    assert (in_step / "AGENTS.md").read_bytes() == (tmp_path / "standards" / "AGENTS.md").read_bytes()
    assert (drifted / "AGENTS.md").read_text(encoding="utf-8") == "edited in place\n"
    assert env["HOME"] == str(tmp_path)


def test_measure_reports_time_and_memory() -> None:
    median, peak = bench.measure((sys.executable, "-c", "pass"), {})
    assert median > 0
    assert peak > 1


@pytest.mark.parametrize(("limit", "code", "verdict"), [(10_000.0, 0, "ok"), (0.0, 1, "OVER BUDGET")])
def test_main_fails_when_a_budget_is_passed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], limit: float, code: int, verdict: str
) -> None:
    quick = bench.Budget("python", (sys.executable, "-c", "pass"), limit, 10_000.0)
    monkeypatch.setattr(bench, "budgets", lambda: [quick])
    monkeypatch.setattr(bench, "RUNS", 2)
    assert bench.main() == code
    assert verdict in capsys.readouterr().out


def test_the_budgets_name_both_shipped_commands() -> None:
    names = [budget.name for budget in bench.budgets()]
    assert names == ["standards-sync --check", "check_plan.py"]
