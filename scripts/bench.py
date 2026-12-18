#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Time and size budgets for the commands this repository ships.

`standards-sync --check` runs from the post-commit and post-merge hooks on
every commit, so its latency is paid on every commit in the clone; the plan
linter runs in every repository's gate. Each is run WARMUP times untimed,
then RUNS times on a fixture (a git clone holding this repository's standard
files, and two targets, one in step and one drifted), and the check fails
when the fastest timed run or the peak resident memory of any run passes its
budget.

The fastest run, not the median, is the statistic: noise on a shared runner
only ever adds time, so the minimum is the least noisy estimate of what the
command costs. The median of ten runs failed on macOS runners at 151 and
167 ms while the same commit measured 64 ms. The warm-up runs absorb the
cold start of the interpreter and file cache that no later run pays.

Measured on 2026-12-16 on a Linux laptop (Python 3.13): 36 ms and 32 ms,
18.4 MiB each, most of it interpreter start-up. The budgets (150 ms,
48 MiB) leave room for slower CI runners and still fail a regression such as
a git call per file or a read of the whole history. Raise one only with the
measurement that justifies it.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from standards_sync import STANDARD_FILES

ROOT = Path(__file__).resolve().parents[1]
RUNS = 10
WARMUP = 2
GIT = ("git", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null")


class Budget(NamedTuple):
    """A command's name, its argv, and its limits."""

    name: str
    argv: tuple[str, ...]
    best_ms: float
    peak_mib: float


def _mib(maxrss: int) -> float:
    """ru_maxrss in MiB: Linux reports KiB, macOS bytes."""
    return maxrss / (1024 * 1024) if sys.platform == "darwin" else maxrss / 1024


def fixture(base: Path) -> dict[str, str]:
    """A source clone with one commit and two targets; returns the environment."""
    source = base / "standards"
    source.mkdir()
    for name in STANDARD_FILES:
        shutil.copy(ROOT / name, source / name)
    git = shutil.which("git") or "git"
    subprocess.run([git, *GIT[1:], "init", "-q", str(source)], check=True)  # noqa: S603
    subprocess.run([git, *GIT[1:], "-C", str(source), "add", "-A"], check=True)  # noqa: S603
    ident = ("-c", "user.name=bench", "-c", "user.email=bench@example.invalid")
    subprocess.run([git, *GIT[1:], "-C", str(source), *ident, "commit", "-qm", "bench"], check=True)  # noqa: S603
    in_step, drifted = base / "in-step", base / "drifted"
    shutil.copytree(source, in_step, ignore=shutil.ignore_patterns(".git"))
    shutil.copytree(source, drifted, ignore=shutil.ignore_patterns(".git"))
    (drifted / "AGENTS.md").write_text("edited in place\n", encoding="utf-8")
    env = dict(os.environ, HOME=str(base), STANDARDS_REPO=str(source))
    env["STANDARDS_TARGETS"] = os.pathsep.join((str(in_step), str(drifted)))
    return env


def _run(argv: tuple[str, ...], env: dict[str, str]) -> tuple[float, float]:
    """One run's wall time (ms) and peak resident memory (MiB).

    Exit status is ignored: the drifted target makes `--check` exit 1 by design.
    os.wait4 gives the run's own resource usage, children of children aside.
    """
    start = time.perf_counter()
    # A fixed argv built in this file; no shell is involved.
    child = subprocess.Popen(argv, env=env, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: S603
    _, _, usage = os.wait4(child.pid, 0)
    child.returncode = 0  # reaped by wait4; tell Popen so it does not warn
    return (time.perf_counter() - start) * 1000, _mib(usage.ru_maxrss)


def measure(argv: tuple[str, ...], env: dict[str, str]) -> tuple[float, float]:
    """Fastest wall time (ms) and peak resident memory (MiB) of RUNS timed runs.

    WARMUP untimed runs go first, so a cold start is never measured.
    """
    for _ in range(WARMUP):
        _run(argv, env)
    runs = [_run(argv, env) for _ in range(RUNS)]
    return min(ms for ms, _ in runs), max(mib for _, mib in runs)


def budgets() -> list[Budget]:
    """The commands measured: the installed entry point and the plan linter."""
    sync = shutil.which("standards-sync") or "standards-sync"
    plan = (sys.executable, str(ROOT / "scripts" / "check_plan.py"), str(ROOT / "docs" / "IMPLEMENTATION-PLAN.md"))
    return [
        Budget("standards-sync --check", (sync, "--check"), 150.0, 48.0),
        Budget("check_plan.py", plan, 150.0, 48.0),
    ]


def main() -> int:
    """Measure every budget; exit 1 when one is exceeded."""
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        env = fixture(Path(tmp))
        for budget in budgets():
            best, peak = measure(budget.argv, env)
            over = best > budget.best_ms or peak > budget.peak_mib
            failed += over
            verdict = "OVER BUDGET" if over else "ok"
            print(
                f"bench: {budget.name}: best of {RUNS} {best:.0f} ms (budget {budget.best_ms:.0f}), "
                f"peak {peak:.1f} MiB (budget {budget.peak_mib:.0f}): {verdict}"
            )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
