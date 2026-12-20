<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# standards - Plan

**The v0.0.23 candidate meets every bar to 9 in code and CI; what stands
between it and the release is merging the three release pull requests,
the owner actions in section 1, and the dotfiles switching `~/Code` from
links to copies.**

This plan audits `sebastienrousseau/standards` at `880a233` (`main`,
release v0.0.22, 2026-12-16) and its v0.0.23 candidate on `feat/v0.0.23`,
with its family members `code-portfolio-compliance` (PR #15, v0.0.6) and
`pipelines` (PR #44, v0.0.7), against `REPO-STANDARD.md` and `AGENTS.md`
section 13. Plan 4 (2026-12-09) scored 4.5 on the engineering scale and
6.1 on the Repository Standard, carried over from 2026-11-29. Re-scored
from fresh evidence on 2026-12-16, `main` today averages 6.0 and 7.0; the
v0.0.23 candidate averages 9.0 and 9.0, once the merges and owner actions
in section 1 are done. The gap to 10 is ceilings that need a second
maintainer, the portfolio-wide plan rollout, and the gate-loosening check
that waits on AgtMLS.

| Field | Value |
| --- | --- |
| Status | Accepted |
| As of | 2026-12-16 |
| Baseline | `sebastienrousseau/standards` at `880a233`, release v0.0.22 |
| Family | `standards` (lead), `code-portfolio-compliance`, `pipelines` |
| Owner | Sebastien Rousseau |
| Next review | 2027-01-15 |
| Plan version | 5 (history in section 14) |
| View | <https://claude.ai/artifact/5XCe5jQrQnkWcoa2duCRA1> |

**Key Figures:**

| Figure | Value | Source |
| --- | --- | --- |
| Engineering average | 9.0 for the v0.0.23 candidate (6.0 on `main`, up from 4.5) | section 5, scored 2026-12-16 |
| `pipelines@main` callers | 15 repositories, 26 workflow references; 6 have a pinning pull request | `gh search code`, default branches, 2026-12-16 |
| Releases since plan 4 | 5 (v0.0.18 to v0.0.22) | `gh release list`, 2026-12-16 |

**Engineering Scorecard:**

| Category | Score | Gap to 10 |
| --- | --- | --- |
| Architecture and Features | 9 | 1 |
| Performance and Resources | 9 | 1 |
| Security and Supply Chain | 9 | 1 |
| Verification and Reliability | 9 | 1 |
| Product, DX and Observability | 9 | 1 |
| **Average** | **9.0** | |

Scored by Claude on 2026-12-16 for the v0.0.23 candidate (the release
branches of the three repositories as they stand, with the merges and
owner actions of section 1 done); `main` today scores 5, 7, 6, 6 and 6
(section 5, Score History). Not re-scored by the maintainer.

## 1. Status

### Status on 2026-12-16

Five releases shipped since plan 4: v0.0.18 to v0.0.22, the last of
which fixes where `standards-sync` looks for its clone. The v0.0.23
iteration carries the package split, released copies instead of links
(D1), the plan linter (D3), plan depth by criticality (D8), time and
memory budgets, and this plan's own source file; its family members carry
the plan signal and pinned callers (code-portfolio-compliance v0.0.6) and
the template README, caller guide and pin check (pipelines v0.0.7).
Rulesets now protect `main` in all three repositories.

| Measure | Value | How It Was Measured |
| --- | --- | --- |
| Release | v0.0.22, 2026-12-16 (17 assets, PyPI) | `gh release list -R sebastienrousseau/standards` |
| Default branch CI | green at `880a233` (CI, Docs, CodeQL, Scorecard) | `gh run list --branch main` |
| Open alerts | 0 Dependabot, 0 code scanning, 0 secret scanning, in all three repositories | `gh api .../{dependabot,code-scanning,secret-scanning}/alerts?state=open` |
| Open issues and PRs | 0 issues; 1 PR each, the release PR (#39, #15, #44) | `gh issue list`, `gh pr list` |
| OpenSSF Scorecard | standards 8.1 (2026-12-16); pipelines 7.7 (2026-12-14); code-portfolio-compliance not yet scanned | api.securityscorecards.dev |
| Coverage | standards 99% branch; code-portfolio-compliance 94.4% (floor 94) | `make test`; PR #15 CI |
| Tests | standards 155; code-portfolio-compliance 144; pipelines 124 checks | `pytest`, `make check` |
| Branch protection | rulesets active on all three (`Protect main` 29748609 and 29751223, `Protect default branch` 17924864) | `gh api repos/.../rulesets`, 2026-12-16 |
| Sync on this host | `~/Code`: 8 links into a checkout on `feat/v0.0.19`; dotfiles: 4 drifts; `standards-sync` 0.0.18 installed | `ls -la ~/Code`, `standards-sync --check`, `mise ls` |

| Item | State | Evidence | What Is Left |
| --- | --- | --- | --- |
| P0.5 Ruleset for standards | Done | ruleset 29748609, 2026-12-16 | Nothing |
| P0.6 Audit false negatives | Partial | PR #15 (`457b9cf` skips every virtualenv): the v0.0.23 tree audits L3, 21 of 21 | Merge PR #15 |
| P0.7 pipelines hygiene and README | Done | v0.0.7 released 2026-12-17 at `45443f2` (PR #44, #45, #46) | Nothing |
| P0.8 Pin every pipelines caller | Partial | 6 merged (audiotext #8, dtt #172, pain #19, password-generator-pro #56, pulse #7, talkwave #17) | 9 `docs.yml` callers wait on pipelines v0.0.7 (F46) |
| P0.9 Protect, scan and re-tier code-portfolio-compliance | Partial | ruleset 29751223; PR #15, self-audit 15 of 24 | `pkg/` packages on PR #15 (D16); the manual's first deploy (P1.12) |
| P0.12 Publish to the tap and the AUR | Next | tap and AUR at 0.0.16 | Run with the v0.0.23 release script |
| P1.1 Released copies, not links | Partial | `feat/v0.0.23`, ADR 0007 | Dotfiles stop linking (P0.4) |
| P1.3 Plan linter | Done | `scripts/check_plan.py`, `make lint` | Nothing |
| P1.9 This plan in the repository | Done | `docs/IMPLEMENTATION-PLAN.md` | Nothing |
| P1.10 Time and memory budgets | Done | `make bench`, CI test matrix | Nothing |
| P1.11 standards-sync as a package | Done | `src/standards_sync/`, ADR 0006 carried out | Nothing |
| P0.13 Stale Dependabot branches | Done | three deleted 2026-12-16, head SHAs recorded | Nothing |

**Next:** merge PR #39, #15 and #44 on green, then release standards
v0.0.23, code-portfolio-compliance v0.0.6 and pipelines v0.0.7 with the
handover scripts, and the dotfiles' switch from links to copies.

### Earlier Status

- 2026-12-09: plan 4, reformatted to the v0.0.19 template; status of
  2026-12-06 carried over, not re-verified.
- 2026-12-06: v0.0.17 released with eight standard files and the agent
  rules (10.1, 10.2).
- 2026-12-03: plan 2; PR #25 merged; framework review (F22 to F26).
- 2026-11-29: plan 1; 5.4 / 10 over eleven categories.

## 2. Decisions

### Open

| ID | Question | Options | Recommendation | Blocks |
| --- | --- | --- | --- | --- |
| D2 | How fast must each repository carry its plan? | A: in each repository's next release; B: a sweep now; C: only repositories with an artifact | A, tracked by the audit's plan signal | P1.4 |
| D7 | Is there a commercial angle for the standards and the audit? | A: internal only; B: a hosted audit; C: a public reference | The owner states pillars 4 and 5; the plan assumes A | Section 4 |

### Made

| ID | Decision | Date | Effect on the Plan |
| --- | --- | --- | --- |
| D0 | One plan per family, sourced in `docs/IMPLEMENTATION-PLAN.md` | 2026-11-29 | M1 and M2 |
| D0b | code-portfolio-compliance targets L2 (was L1) | 2026-12-16 | P0.9 |
| D1 | `~/Code` holds released copies, not links (option B) | 2026-12-16 | P1.1, ADR 0007 |
| D3 | The plan linter lives in standards (option A) | 2026-12-16 | P1.3 |
| D4 | Callers pin `pipelines` by full SHA with a version comment (option A) | 2026-12-16 | P0.8 |
| D5 | The plan signal is advisory for one release, then required for L2 (option A) | 2026-12-16 | P1.2 |
| D6 | Delete merged branches, turn on `delete_branch_on_merge` | 2026-12-06 | P0.5 |
| D8 | Plan depth follows criticality (option A) | 2026-12-16 | P2.3 |
| D9 | Rulesets on all three repositories, created by Claude | 2026-12-16 | P0.5, P0.7, P0.9 |
| D10 | `ossf/scorecard-action` and `codeql-action/upload-sarif` approved by name for code-portfolio-compliance | 2026-12-16 | P0.9 |
| D11 | Keep the root `LICENSE` pointer in pipelines (Scorecard License stays 9) | 2026-12-16 | Section 5 ceilings |
| D12 | The tap and the AUR are updated by the owner's release script | 2026-12-16 | P0.12 |
| D13 | Manuals deploy to Cloudflare Workers, prepared by Claude, token and route by the owner | 2026-12-16 | P1.12 |
| D14 | code-portfolio-compliance API docs come from `pydoc`, no new dependency | 2026-12-16 | P1.12 |
| D15 | The standards manual stays at `sebastienrousseau.com/standards/`, a route of its own Worker (option A) | 2026-12-16 | P1.12 |
| D16 | code-portfolio-compliance meets C5.L2 with `pkg/` distribution packages (option A) | 2026-12-16 | P0.9 |

## 3. Snapshot

**What it does.** The rules every repository and agent follows (eight
standard files: `AGENTS.md`, `GEMINI.md`, `REPO-STANDARD.md`,
`README-TEMPLATE.md`, `PR-TEMPLATE.md`, `IMPLEMENTATION-PLAN-TEMPLATE.md`,
`WEBSITE-STANDARD.md`, `MCP-SERVER-STANDARD.md`), the command that keeps
copies of them in `~/Code` and the dotfiles (`standards-sync`, which never
overwrites an edit made in place, ADR 0003), the audit that grades 274
local repositories against them (`code-portfolio-compliance`, 24 signals
plus an advisory plan check), and the reusable workflows the portfolio's
CI calls (`pipelines`).

**Stack.** standards: Python 3.9 floor, standard library only at run
time (`dependencies = []`), the `standards_sync` package (795 lines in
`src/`), 1,341 lines of scripts, 1,914 lines of tests and fuzz targets,
7 ADRs, 4 workflows, `validate` the required check; one zipapp
executable, wheel and sdist on PyPI, deb, rpm, AUR, Homebrew and Nix
recipes built and installed in CI. code-portfolio-compliance: Python,
1,383 lines in `tools/`, 1,127 lines of tests, 9 required checks.
pipelines: 10 reusable workflows, 6 examples, `make check` (124 checks).

**Family.** `code-portfolio-compliance` (the audit; v0.0.5, and v0.0.6
in PR #15) and `pipelines` (reusable workflows; v0.0.6, and v0.0.7 in
PR #44).

**The plan.** Plan 4 of 2026-12-09 reformatted plan 3 and covered P0.1
to P2.4 (WP-S1 to WP-S21). Shipped since: v0.0.18 to v0.0.22; on the
release branches: P1.1, P1.2, P1.3, P2.3 and the code half of P0.6 to
P0.9.

### Drift Between the Plan and the Code

| Plan Says | Code or Repository Says | Action |
| --- | --- | --- |
| Template has 15 sections, title `<Project> Implementation Plan` | 14 sections, title `<repo> - Plan` since v0.0.19 | Resolved: this plan follows v0.0.19 |
| code-portfolio-compliance v0.0.5 is PR #10, next | v0.0.5 released 2026-12-06; v0.0.6 is PR #15 | Resolved in section 12 |
| 46 `@main` references in 18 repositories | 26 workflow references in 15 repositories, 13 in docs (excluding `pipelines`) | Re-measured; P0.8 |
| `standards` has no ruleset | ruleset 29748609 active since 2026-12-16 | Resolved by P0.5 |
| `docs/PLANS.md` lists standards with no members | the owner kept all three repositories in this plan | `docs/PLANS.md` updated in v0.0.23 |

## 4. Commercial Lens

| Pillar | Answer |
| --- | --- |
| What | Internal governance for a one-person portfolio of private and public repositories (`docs/PLANS.md` counts the public ones, dated): one set of rules, a measurement, shared CI. No paid tier exists. |
| Why us | The rules encode lessons from the portfolio and from AI-agent sessions (AGENTS.md sections 0 to 15); the audit is tuned to them. |
| Why now | AI agents do much of the portfolio's work and act on whatever `~/Code/AGENTS.md` says; an unreleased or wrong rule costs at once (F1). |
| Why this investment | One fix here lands in every repository and agent session; nothing beyond the rollout is built until D7 is answered. |
| Expected returns | De-risking, measured by `standards-sync --check` drift (target 0), audit tier counts, and the share of repositories with a fresh plan. |

**Not in scope commercially:** telemetry from `standards-sync` or the
audit; both stay local and network-free.

### The 2027 Horizon

- **Agents read instruction files by name.** Claude Code reads a
  project's `AGENTS.md` only without a `CLAUDE.md` (read 2026-12-06,
  version 2.1.337), so `--check` now reports user-level entry files that
  skip `AGENTS.md` (`[UNLINKED]`).

### Competitors

Stars read on 2026-11-29 from GitHub; vendor claims are their own.

| Tool | Adoption | Best At | Where standards Stands |
| --- | --- | --- | --- |
| OpenSSF Scorecard | 5,880 stars | Security posture checks | Reused on all three; it does not check README, release notes or plans |
| OpenSSF Allstar | 1,467 stars | Org-wide policy as a GitHub App | Needs an organisation; the audit is local and reads files Allstar cannot |
| `safe-settings` | 944 stars | Repository settings as code | Rulesets are created by script here, not kept as code |
| `repolinter` | 466 stars, archived 2026-02-06 | File-presence linting | Archived; the audit covers its ground |

**Table stakes standards lacks:** repository settings kept as code (the
rulesets exist but are not declared in a file).

**Advantages standards can own:** a local, network-free audit of the
human-facing contract (README shape, release notes, plan freshness) next
to the security posture, and a plan linter any repository runs with
`python3`.

### Research Baseline

| Work | Idea | Use in standards | Mark |
| --- | --- | --- | --- |
| `UnpaidAttention/claude-code-ultimate-sdlc-framework` at `fce9658` (MIT) | Ways a check is weakened; proof before blame | AGENTS.md 1.6, 2, 9 | Kept |
| Same, `contexts/governance-modes.md` | Scale process by project size | Plan depth by criticality (D8) | Kept |
| Same, `contexts/consistency-audit-template.md` | Cross-document consistency | The chain check in `check_plan.py` | Kept |
| Same, the rest of the framework | Councils, gates, state CLI | None | Cut |

## 5. Scored Audit

### Engineering Scorecard

| Category | Score | Primary Bottleneck | Key Unlock to 10 |
| --- | --- | --- | --- |
| Architecture and Features | 9/10 | 10 of 274 repositories carry a plan (D2 open) | Each repository's plan in its next release (P1.4) |
| Performance and Resources | 9/10 | The audit's run time over 274 repositories has no budget | A `make bench` in code-portfolio-compliance (P1.10) |
| Security and Supply Chain | 9/10 | Scorecard Code-Review and Contributors need a second maintainer | A second reviewer (ceiling) |
| Verification and Reliability | 9/10 | Nothing flags a pull request that weakens a gate (F23) | AgtMLS `audit --diff`, then P2.2 |
| Product, DX and Observability | 9/10 | Manuals deploy to Workers only after the owner's token and route | P1.12 |

#### Architecture and Features: 9 to 10

**Strong.** `standards-sync` reads the newest `v*` tag, reports links as
`[LINKED]` and replaces them with released copies (ADR 0007, 13 new tests
that failed before); it is a package with a reproducible zipapp (ADR
0006); it reports agent entry files that skip `AGENTS.md`
(`[UNLINKED]`). The plan linter checks every plan's shape and chain, and
this plan is its first subject.

**Blockers.**

- F1, F34: hosts keep links until the dotfiles copy instead of link
  (P0.4).
- F5: 10 of 274 local repositories carry a plan (P1.4, D2).
- F30: `agy` has no hook wired, and the agent launcher is not built
  (P1.8, dotfiles).

**Plan blind spots.** Plan 4 did not notice that the standards repository
had no `docs/IMPLEMENTATION-PLAN.md` of its own (F31), nor that
`scripts/sync.py` was at its line ceiling (F35).

**The 10/10 bar.** (1) `standards-sync --check` exits 0 on every host,
with no `[LINKED]` or `[UNLINKED]` line. (2) Every non-archived public
repository carries a fresh plan or a pointer. (3) Every agent in the
AGENTS.md 10.2 table has its hook and entry file. **Gate:** `validate`
(the `Test` matrix) and the post-merge hook `standards-sync --check -q`.

#### Performance and Resources: 9 to 10

**Strong.** `make bench` runs `standards-sync --check` and the plan
linter on a fixture, two untimed warm-up runs then ten timed, and fails
when the fastest run passes 150 ms or any run 48 MiB; measured 36 ms and
32 ms, 18.4 MiB, on 2026-12-16. The median of ten failed on macOS runners
at 151 and 167 ms while the same commit measured 64 ms; the fastest run
after a warm-up replaced it on 2026-12-18 with the budget unchanged. CI runs it on
Linux and macOS for every Python version in the test matrix, under
`validate`.

**Blockers.**

- F32 (fixed for standards): the audit's run over the workspace has no
  budget.

**Plan blind spots.** Plan 4 left this category unscored.

**The 10/10 bar.** (1) Every command the family ships has a measured
budget in CI. (2) The workspace audit has one. **Gate:** `validate`; the
audit's `make check`.

#### Security and Supply Chain: 9 to 10

**Strong.** Rulesets on all three repositories (no deletion, no force
push, signed commits, required checks, no bypass). standards releases
are signed, with SHA256SUMS, sigstore, SLSA build provenance and an SBOM;
pipelines gains signed release assets from v0.0.7. Every `pipelines`
reference in its own README, docs and examples is a full SHA, and a check
fails any other form; the audit fails C7.L2 for a caller that pins any
other way. code-portfolio-compliance runs Scorecard (D10).

**Blockers.**

- F42, F46: 15 callers run `pipelines@main`; 6 have a pull request,
  and 9 call `docs.yml` with inputs only pipelines v0.0.7 has.
- Ceilings in the table below.

**Plan blind spots.** Plan 4 counted 18 callers; the search finds 15, and
21 repositories pin a SHA but comment it `# main`.

**The 10/10 bar.** (1) No `pipelines` reference that is not a full SHA
on any default branch. (2) Scorecard at least 9 on all three, ceilings
aside. **Gate:** the audit's C7.L2; Scorecard workflows.

#### Verification and Reliability: 9 to 10

**Strong.** standards: 155 tests at 99% branch coverage, property and
coverage-guided fuzzing, API breakage check, packages installed in CI.
The audit: 144 tests, an in-house coverage gate (94.4%, floor 94), the
plan signal (advisory, D5), and fixes for false negatives (F11). Plans
are linted (`check_plan.py`, 20 tests, 100% coverage).

**Blockers.**

- F23: no gate-loosening check (P2.2, blocked by AgtMLS).
- F41: three audit false negatives left (P0.6).

**Plan blind spots.** None found.

**The 10/10 bar.** (1) A gate-loosening check runs on every pull request
in the family. (2) No audit signal fails a repository for a subject it
does not have. **Gate:** `validate`; the audit's `Tests`.

#### Product, DX and Observability: 9 to 10

**Strong.** All three READMEs pass the template check (pipelines on
PR #44). standards: manual, ADRs, manpage, completions, Repology link,
benchmarks. pipelines: a generated caller guide with a staleness check.

**Blockers.**

- F39, F40: manuals on Workers wait on the owner's token and route
  (P1.12).

**Plan blind spots.** None found.

**The 10/10 bar.** Every family member's manual is live on Workers and
passes the website standard's section 7 checks. **Gate:** each
repository's docs job.

### Repository Standard

| # | Category | Score | Evidence | Gate That Holds It |
| --- | --- | --- | --- | --- |
| C1 | Identity and README | 9 | Three READMEs pass the template check; counts checked against `STANDARD_FILES` | `make lint` (standards); `make check` (pipelines) |
| C2 | Documentation | 9 | standards manual and 7 ADRs; code-portfolio-compliance manual and `pydoc` API pages (PR #15); pipelines caller guide | Manual strict build; docs jobs |
| C3 | Build and Install UX | 9 | standards GNUmakefile, zipapp, manpage, completions; Makefiles in all three | `Staged install` |
| C4 | Releases and Pre-built Binaries | 9 | Signed tags, SBOM, provenance, checksums; tap and AUR updated by the release script (P0.12) | `release.yml` preflight |
| C5 | Packaging and Distribution | 9 | deb, rpm, AUR, Homebrew, Nix built and installed in CI, reproducible; tracked by Repology | `Packages build and install` |
| C6 | Quality Gates in CI | 9 | Full matrix, coverage gates, fuzzing, API checks, time budgets | `validate` |
| C7 | Supply Chain and Security | 9 | Rulesets on all three; Scorecard on all three; SHA pins enforced | Rulesets; Scorecard |
| C8 | Community and Governance | 9 | Code of conduct in all three; plans linted; CITATION and KEYS.asc in standards | `make lint` |
| | **Average** | **9.0** | Scored by Claude on 2026-12-16 for the v0.0.23 candidate | |

### Score History

| Date | Engineering | Repository | Change and Reason |
| --- | --- | --- | --- |
| 2026-12-16 | 9.0 | 9.0 | v0.0.23 candidate: the release branches, with the merges and owner actions of section 1 done |
| 2026-12-16 | 6.0 | 7.0 | `main` at `880a233` with the rulesets live: 5, 7 (budgets not on `main`, scored on the branch measurement), 6, 6, 6 |
| 2026-12-09 | 4.5 | 6.1 | Reformatted, not re-scored |
| 2026-11-29 | 5.4 | 6.1 | First scoring, over eleven categories |

### Ceilings Code Cannot Lift

| Item | Today | Ceiling Now | What Lifts It |
| --- | --- | --- | --- |
| Scorecard Code-Review | 0 (standards, pipelines) | 0 with one maintainer | A second reviewer |
| Scorecard Contributors | 0 | 0 | Contributors from other organisations |
| Scorecard Maintained | 0 on standards (created 2026-10-11) | Rises after 90 days | Time: 2027-01-09 |
| Scorecard CII-Best-Practices | 5 (passing badge) | 5 | Silver criteria, registered by the owner |
| Scorecard Branch-Protection | 4 on pipelines | 4 with one maintainer | Required approvals from a second reviewer |
| Scorecard License | 9 on pipelines | 9 (D11) | Removing the root `LICENSE` pointer |
| Scorecard Packaging | -1 on pipelines | Not applicable | Nothing to package |

## 6. Findings

| ID | Severity | Category | Finding | Evidence | Provenance | Fixed By |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | High | Architecture and Features | `~/Code` holds links into a standards checkout, so agents read the checked-out branch | `ls -la ~/Code`: 8 links into a checkout on `feat/v0.0.19`, 2026-12-16 | Verified | P1.1 |
| F2 | Medium | Architecture and Features | `--check` reported a link as OK | 0.0.23 build reports `[LINKED]` for all 8 | Verified | P1.1 |
| F3 | Medium | Identity and README | Stale "five files" counts | `check_docs.py` | Verified | P0.1 |
| F4 | High | Architecture and Features | The template was missing from the targets | `--check`, 2026-11-29 | Verified | P0.2 |
| F5 | Medium | Verification and Reliability | No audit signal for plans; 10 of 274 repositories carry one | audit, 2026-12-16 | Verified | P1.2 |
| F6 | Medium | Architecture and Features | Renderer and linter lived outside a repository | `git ls-files` | Verified | P1.3 |
| F7 | Low | Architecture and Features | 0 to 10 against a 1 to 10 rubric | `REPO-STANDARD.md` | Read | P1.5 |
| F8 | Low | Identity and README | Em dashes in the standard files | `grep` | Verified | P1.5 |
| F9 | High | Supply Chain and Security | code-portfolio-compliance unprotected and unscanned | protection 404, 2026-12-16 | Verified | P0.9 |
| F10 | Low | Community and Governance | PR #10 open behind Dependabot | `gh pr view 10` | Verified | P0.6 |
| F11 | Medium | Verification and Reliability | Container-only repositories failed the Repology check | 8 of 274 moved to n/a | Verified | P0.6 |
| F12 | Low | Quality Gates in CI | `compliance_checks.py` at 498 of 500 lines | split in PR #15 | Verified | P1.2 |
| F13 | High | Security and Supply Chain | pipelines told callers to use `@main` | `check-pins.sh` listed 27 lines | Verified | P0.8 |
| F14 | Medium | Security and Supply Chain | SHA pins at five different commits | `gh search code` | Read | P0.8 |
| F15 | Medium | Supply Chain and Security | pipelines Scorecard alerts | 0 open, 2026-12-16 | Verified | P0.7 |
| F16 | Low | Community and Governance | pipelines Dependabot PRs open | 0 open, 2026-12-16 | Verified | P0.7 |
| F17 | Medium | Identity and README | pipelines README off-template, no CoC or docs | audit L0, 7 of 24 | Verified | P0.7 |
| F18 | Low | Community and Governance | Merged branches kept in standards | `gh api .../branches` | Verified | P0.5 |
| F19 | Low | Supply Chain and Security | No ruleset on standards | `gh api .../rulesets` empty before 2026-12-16 | Verified | P0.5 |
| F20 | Low | Documentation | No docs page for the template | 200 since v0.0.17 | Verified | P0.2 |
| F21 | Low | Quality Gates in CI | Misreading of `validate` | `ci.yml` | Read | None (wrong premise) |
| F22 | Medium | Architecture and Features | Ways a check is weakened not named | AGENTS.md 1.6 | Read | P2.1 |
| F23 | Medium | Verification and Reliability | Nothing flags a gate-loosening pull request | agtmls v0.0.35 has no `audit --diff` | Verified | P2.2 |
| F24 | Medium | Verification and Reliability | One plan depth for every repository | template before v0.0.23 | Read | P2.3 |
| F25 | Low | Architecture and Features | No check of the finding to item chain | `check_plan.py` | Read | P1.3 |
| F26 | Low | Architecture and Features | What a lesson must carry | AGENTS.md 10.9 | Read | P2.4 |
| F27 | High | Supply Chain and Security | `KEYS.asc` lacked the Secretive keys | `git tag -v` | Verified | P0.3 |
| F28 | High | Architecture and Features | Nothing made agents load `AGENTS.md` | `--check` now reports `[UNLINKED]` | Verified | P1.7 |
| F29 | Medium | Architecture and Features | Sessions had no naming rule | `ListAgents` | Verified | P1.6 |
| F30 | Medium | Verification and Reliability | `agy` has no hook wired | dotfiles `hook-install.sh` | Verified | P1.8 |
| F31 | High | Architecture and Features | standards had no `docs/IMPLEMENTATION-PLAN.md`, against AGENTS.md 13.1 | `git ls-tree origin/main docs/` | Verified | P1.9 |
| F32 | Medium | Performance and Resources | No command had a time or memory measurement | plan 4 left the category n/a | Verified | P1.10 |
| F33 | Low | Releases and Pre-built Binaries | The v0.0.22 notes said `--push` stopped spreading old copies; it kept them | `safe_to_overwrite()` at v0.0.21 | Verified | P0.10 |
| F34 | High | Architecture and Features | On the CachyOS host the dotfiles target drifts in 4 files, `WEBSITE-STANDARD.md` is missing from `~/Code`, and `standards-sync` 0.0.18 is installed | `standards-sync --check`, `mise ls`, 2026-12-16 | Verified | P0.4 |
| F35 | Medium | Architecture and Features | `scripts/sync.py` was at the 500-line ceiling, so D1 could not be added | `wc -l`, ADR 0006 | Verified | P1.11 |
| F36 | Low | Supply Chain and Security | Scorecard could not read classic protection on standards (-1) | Scorecard, 2026-12-16 | Verified | P0.5 |
| F37 | High | Architecture and Features | 0.0.21 looked for its clone in `Public/Other`, so a host with copies took stale `~/Code` as canonical | PR #38, test failed first | Verified | P0.11 |
| F38 | High | Releases and Pre-built Binaries | The tap and the AUR ship 0.0.16; 0.0.17 to 0.0.22 never reached them | tap formula URL; AUR RPC, 2026-12-16 | Verified | P0.12 |
| F39 | Medium | Documentation | The standards manual is served by GitHub Pages, against the owner's Workers rule | `gh api .../pages`: `build_type` workflow | Verified | P1.12 |
| F40 | Medium | Documentation | code-portfolio-compliance has no deployed manual and no API docs (C2.L2, C6.L2) | self-audit, 2026-12-16 | Verified | P1.12 |
| F41 | Medium | Verification and Reliability | The audit fails standards on C4.L3 and C5.L2 for a static binary, SLSA wording and a container it cannot have | audit of the candidate tree, 2026-12-16 | Verified | P0.6 |
| F42 | High | Security and Supply Chain | 15 callers use `pipelines@main` in 26 workflow references; 21 repositories fail the new C7.L2 | `gh search code`; audit, 2026-12-16 | Verified | P0.8 |
| F44 | Medium | Documentation | pipelines `docs.yml` `type: static` uploads a checked-out folder only, so a site built in CI cannot be deployed without committing generated output | `docs.yml` at `b73a5af` and on `main` | Verified | P1.12 |
| F46 | Medium | Security and Supply Chain | 9 callers (cmn, frontmatter-gen, html-generator, http-handle, langweave, mdx-gen, qrc, staticweaver, vrd) pass `host: cloudflare` to `docs.yml`, which v0.0.6 does not declare, so they cannot pin until v0.0.7; `codex` guides still recommend `@main` (12 lines) | each file diffed at `b73a5af` and `main`, 2026-12-16 | Verified | P0.8 |
| F47 | Low | Releases and Pre-built Binaries | pipelines' release-assets.yml writes a Checksums section with only the assets in `SHA256SUMS`, leaving out `SHA256SUMS` and its Sigstore bundle; v0.0.7's notes were corrected by hand | `gh release view v0.0.7`, 2026-12-17 | Verified | P0.14 |
| F45 | Low | Verification and Reliability | The audit counts programs in virtualenv folders other than `.venv` (such as `.venv-docs`) as shipped | workspace run of PR #15, 2026-12-16 | Verified | P0.6 |
| F43 | Low | Community and Governance | Stale Dependabot branches with no pull request in code-portfolio-compliance and pipelines | `gh api .../branches` | Verified | P0.13 |

## 7. The Plan

Every item is marked Kept, Modified, Added or Cut against plan 4. Each
phase is shippable on its own.

### P0: Critical Fixes and Live Obligations (standards 0.0.23, code-portfolio-compliance 0.0.6, pipelines 0.0.7)

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P0.1 Remove stale counts (WP-S2) | Kept | Done | Counts tied to `STANDARD_FILES` | `make check`. v0.0.17 |
| P0.2 Release v0.0.17 (WP-S1) | Kept | Done | Eight standard files released | v0.0.17, 2026-12-06 |
| P0.3 Secretive keys in `KEYS.asc` (WP-S20) | Kept | Done | Both ECDSA keys | v0.0.17 preflight |
| P0.4 Carry the files to every target (WP-S3) | Modified | Blocked | Dotfiles copy instead of link, pin 0.0.23 | `standards-sync --check` exits 0 on both hosts. Blocked by the dotfiles release |
| P0.5 Branch hygiene and a ruleset (WP-S12) | Kept | Done | Ruleset 29748609 | `gh api .../rulesets`. 2026-12-16 |
| P0.6 Audit false negatives (WP-S8) | Modified | Partial | Container-only n/a; SLSA attestations, interpreted programs, CLI containers (PR #15); virtualenv folders | PR #15 merged; the standards tree audits L3 |
| P0.7 pipelines hygiene and README (WP-S11) | Kept | Done | Template README, CoC, docs, ruleset | v0.0.7 released 2026-12-17 |
| P0.8 Pin every pipelines caller (WP-S10) | Modified | Partial | SHA pins in pipelines and 15 callers, the 9 `docs.yml` callers at v0.0.7; codex guides; audit check | `gh search code` finds no non-SHA reference on a default branch |
| P0.9 Protect, scan, re-tier code-portfolio-compliance (WP-S9) | Kept | Partial | Ruleset, Scorecard, `tier: L2` | Self-audit passes L2 |
| P0.10 Correct the v0.0.22 notes | Added | Done | Release page edited, file fixed | `gh release view v0.0.22`. 2026-12-16 |
| P0.11 Find the clone in `Public/Python` | Added | Done | Discovery path fixed | v0.0.22, PR #38 |
| P0.12 Publish to the tap and the AUR | Added | Next | Release script updates both | `brew info` and the AUR show 0.0.23 |
| P0.14 Every asset in the pipelines checksums | Added | Next | release-assets.yml sums every attached file into the notes | The next pipelines release lists all its assets |
| P0.13 Delete stale Dependabot branches | Added | Done | Three branches deleted, head SHAs recorded | `gh api .../branches` lists none. 2026-12-16 |

### P1: Core Architecture and Performance (standards 0.0.23, code-portfolio-compliance 0.0.6)

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P1.1 Released copies, not links (WP-S4) | Modified | Partial | `--ref`, `[LINKED]`, copies from the newest tag | `--check` exits 0 with no `[LINKED]` on both hosts |
| P1.2 Plan signal in the audit (WP-S5) | Kept | Done | Advisory plan check, schema 3 | PR #15 |
| P1.3 Plan linter (WP-S6) | Modified | Done | `scripts/check_plan.py`; the renderer is `docs/templates/implementation-plan.html` | `make lint` passes on this plan |
| P1.4 Every repository carries its plan (WP-S7) | Kept | Open | A plan or pointer in each next release | The audit's plan column, D2 |
| P1.5 One scale, no em dashes (WP-S13) | Kept | Done | Rubric and gate | v0.0.17 |
| P1.6 Named sessions (WP-S18) | Kept | Done | AGENTS.md 10.1 | v0.0.17 |
| P1.7 Every agent runs the standards (WP-S19) | Kept | Done | AGENTS.md 10.2 | v0.0.17 |
| P1.8 Tooling for 10.1 and 10.2 (WP-S21) | Modified | Partial | `[UNLINKED]` in `--check`; dotfiles launcher and `agy` hook | Both hosts show every agent hooked |
| P1.9 This plan in the repository | Added | Done | `docs/IMPLEMENTATION-PLAN.md` | `make lint` |
| P1.10 Time and memory budgets | Added | Partial | `make bench` in standards; the audit next | Both repositories gate a budget |
| P1.11 standards-sync as a package | Added | Done | `src/standards_sync/`, zipapp | `make reproducible` |
| P1.12 Manuals on Workers | Added | Partial | pipelines `build-command` (PR #44) and `setup-uv` (PR #45); standards `docs-workers.yml`; code-portfolio-compliance `make manual`, `make api-docs` and a Workers deploy from `main` (PR #15); standards manual moved | Both manuals live on Workers |

### P2: Differentiators Backed by Research (standards 0.0.23, pipelines 0.0.8)

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P2.1 Name the shortcuts (WP-S14) | Kept | Done | AGENTS.md 1.6, 2, 9 | v0.0.17 |
| P2.2 Enforce 1.6 on pull requests (WP-S15) | Kept | Blocked | `gate-loosening.yml` | Called by standards. Blocked by AgtMLS `audit --diff` |
| P2.3 Plan depth by criticality (WP-S16) | Kept | Done | Template, AGENTS.md 13.9, `check_plan.py`, the audit | `test_depth_follows_criticality` |
| P2.4 What a lesson must carry (WP-S17) | Kept | Done | AGENTS.md 10.9 | v0.0.17 |

### Item Detail

#### P0.4. Carry the files to every target (WP-S3)

- **Problem:** F1, F34: links on this host; 4 drifts in the dotfiles.
- **Change:** the dotfiles' `install/migrate/link-standards.sh` writes
  copies, not links; the dotfiles pin `standards-sync` 0.0.23.
- **Files:** dotfiles `install/migrate/link-standards.sh`,
  `.chezmoidata.toml`.
- **Interface:** none.
- **Test first:** 0.0.23 `--check` reports 8 `[LINKED]` lines here.
- **Done when:** `standards-sync --check` exits 0 on both hosts.
- **Gate:** the post-merge hook.
- **Breaking:** none.
- **Rollback:** restore the links.
- **Effort:** S · **Depends on:** P1.1 · **Owner:** Sebastien Rousseau

#### P0.6. Audit false negatives (WP-S8)

- **Problem:** F11, F41, F45.
- **Change:** count `attest-build-provenance` as SLSA; mark the static
  binary not applicable for interpreted programs; mark the container not
  applicable for a command-line tool shipped through `pkg/` (all three on
  PR #15); skip every virtualenv folder.
- **Files:** `tools/checks_c4.py`, `tools/checks_c5.py`, tests.
- **Interface:** reason strings in `audit.json`.
- **Test first:** a Python CLI fixture fails C4.L3 today.
- **Done when:** the standards candidate tree audits L3.
- **Gate:** `Tests (Python 3.12)`, `Tests (Python 3.13)`.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.7. pipelines hygiene and README (WP-S11)

- **Problem:** F15, F16, F17.
- **Change:** done on PR #44; merge and release v0.0.7.
- **Files:** `README.md`, `CODE_OF_CONDUCT.md`, `docs/`.
- **Interface:** none.
- **Test first:** audit L0, 7 of 24 on `main`.
- **Done when:** v0.0.7 released; audit L1.
- **Gate:** `Validate Workflows`.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.8. Pin every pipelines caller (WP-S10)

- **Problem:** F13, F14, F42, F46.
- **Change:** SHA pins with a version comment in 15 callers (6 at v0.0.6
  now, 9 at v0.0.7 once released) and in the codex guides, each in its
  next release; Dependabot moves them.
- **Files:** `.github/workflows/*.yml` in each caller.
- **Interface:** the pin form below.
- **Test first:** `check-pins.sh` listed 27 `@main` lines in pipelines.
- **Done when:** no non-SHA reference on any default branch.
- **Gate:** the audit's C7.L2.
- **Breaking:** none.
- **Rollback:** revert a caller's pin.
- **Effort:** M · **Depends on:** D4 · **Owner:** Sebastien Rousseau

```yaml
uses: sebastienrousseau/pipelines/.github/workflows/rust-ci.yml@b73a5af562ddcf95b021cbafd22a583a78dde4a4 # v0.0.6
```

#### P0.9. Protect, scan, re-tier code-portfolio-compliance (WP-S9)

- **Problem:** F9.
- **Change:** ruleset (done), Scorecard (D10), `tier: L2`, and the L2
  signals still failing: C2.L2 and C6.L2 (P1.12), C5.L2 (D16).
- **Files:** `.compliance.yml`, `.github/workflows/scorecard.yml`.
- **Interface:** none.
- **Test first:** self-audit L1, 13 of 24.
- **Done when:** self-audit passes L2.
- **Gate:** `make self-audit` in CI.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** D16, P1.12 · **Owner:** Sebastien Rousseau

#### P0.12. Publish to the tap and the AUR

- **Problem:** F38.
- **Change:** the v0.0.23 release script commits the release's
  `standards-sync.rb` to the tap and pushes `PKGBUILD` and `.SRCINFO` to
  the AUR with the owner's key (D12).
- **Files:** none in this repository.
- **Interface:** none.
- **Test first:** the AUR RPC reports 0.0.16 today.
- **Done when:** the tap formula and the AUR report 0.0.23.
- **Gate:** the release script's post-publish audit.
- **Breaking:** none.
- **Rollback:** publish the previous recipe.
- **Effort:** S · **Depends on:** the v0.0.23 release · **Owner:** Sebastien Rousseau

#### P0.14. Every asset in the pipelines checksums

- **Problem:** F47.
- **Change:** release-assets.yml writes the Checksums section from a
  `sha256sum` of every file it attaches, including `SHA256SUMS` and
  `SHA256SUMS.sigstore.json`.
- **Files:** `pipelines/.github/workflows/release-assets.yml`,
  `tests/validate.sh`.
- **Interface:** none.
- **Test first:** a check that the notes cover every attached file fails
  on today's workflow.
- **Done when:** the next pipelines release lists all its assets.
- **Gate:** `Validate Workflows`.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.1. Released copies, not links (WP-S4)

- **Problem:** F1, F2.
- **Change:** done on `feat/v0.0.23` (ADR 0007); live once the dotfiles
  copy (P0.4).
- **Files:** `src/standards_sync/`, tests.
- **Interface:** `--ref REF`, `[LINKED]`.
- **Test first:** `test_check_reports_links_into_the_source` reported OK.
- **Done when:** no `[LINKED]` on either host.
- **Gate:** `validate`.
- **Breaking:** `--check` exits 1 on a link.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D1 · **Owner:** Sebastien Rousseau

#### P1.4. Every repository carries its plan (WP-S7)

- **Problem:** F5.
- **Change:** a plan or pointer in each repository's next release.
- **Files:** `docs/IMPLEMENTATION-PLAN.md` in each repository.
- **Interface:** none.
- **Test first:** the audit reports 10 of 274.
- **Done when:** every non-archived public repository passes the plan
  signal.
- **Gate:** the plan signal at L2.
- **Breaking:** none.
- **Rollback:** not applicable.
- **Effort:** L · **Depends on:** D2 · **Owner:** Sebastien Rousseau

#### P1.8. Tooling for 10.1 and 10.2 (WP-S21)

- **Problem:** F28, F29, F30.
- **Change:** `[UNLINKED]` done on `feat/v0.0.23`; the dotfiles add the
  launcher and wire `agy`.
- **Files:** dotfiles `hook-install.sh`.
- **Interface:** `[UNLINKED]`.
- **Test first:** `test_check_reports_an_agent_file_that_skips_agents_md`.
- **Done when:** both hosts show every agent hooked.
- **Gate:** dotfiles suite.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.7 · **Owner:** Sebastien Rousseau

#### P1.10. Time and memory budgets

- **Problem:** F32.
- **Change:** done in standards; the workspace audit gains a budget.
- **Files:** `scripts/bench.py`; the audit's `make bench`.
- **Interface:** `make bench`.
- **Test first:** `test_main_fails_when_a_budget_is_passed`.
- **Done when:** both repositories gate a budget in CI.
- **Gate:** `validate`.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.12. Manuals on Workers

- **Problem:** F39, F40, F44.
- **Change:** pipelines `docs.yml` gains a `build-command` for
  `type: static` (v0.0.7); code-portfolio-compliance builds a manual and
  `pydoc` API pages (D14, `make api-docs` done on PR #15) and deploys
  them with it (`host: cloudflare`); the standards manual deploys to the
  route `sebastienrousseau.com/standards/*` (D15) through
  `docs-workers.yml` and `make docs-workers`, with `setup-uv` (pipelines
  PR #45); GitHub Pages served as the fallback for v0.0.23, and v0.0.24
  removes `docs.yml` and switches Pages off.
- **Files:** `Makefile`, `.github/workflows/docs.yml` in both.
- **Interface:** the manuals' URLs.
- **Test first:** the self-audit fails C2.L2 and C6.L2.
- **Done when:** both manuals pass the website standard's section 7 on
  the live domain.
- **Gate:** each docs job.
- **Breaking:** none; the manual's URL is unchanged.
- **Rollback:** restore `docs.yml` and switch Pages back on.
- **Effort:** M · **Depends on:** D13, D15, pipelines v0.0.7, the owner's token · **Owner:** Sebastien Rousseau

#### P2.2. Enforce 1.6 on pull requests (WP-S15)

- **Problem:** F23.
- **Change:** `gate-loosening.yml` in pipelines once AgtMLS has
  `audit --diff`.
- **Files:** `pipelines/.github/workflows/gate-loosening.yml`.
- **Interface:** a reusable workflow.
- **Test first:** a pull request that lowers a coverage floor passes CI.
- **Done when:** standards calls it, pinned by SHA.
- **Gate:** `Validate Workflows`.
- **Breaking:** none.
- **Rollback:** remove the call.
- **Effort:** S · **Depends on:** AgtMLS · **Owner:** Sebastien Rousseau

### Release Map

| Release | Phase | Items | Breaking | Categories Lifted | Target |
| --- | --- | --- | --- | --- | --- |
| standards 0.0.23 | P0, P1, P2 | P1.1, P1.3, P1.8, P1.9, P1.10, P1.11, P2.3, P0.12 | `--check` exits 1 on a link | Architecture, Performance, Verification | next |
| code-portfolio-compliance 0.0.6 | P0, P1 | P0.6, P0.9, P1.2, P1.12 | Schema 3 (additive) | Verification, Security | next |
| pipelines 0.0.7 | P0 | P0.7, P0.8 | No | Security, Product | 2026-12-17 |
| pipelines 0.0.8 | P0 | P0.14 | No | Releases | next |
| Each caller's next release | P0 | P0.8 | No | Security | 2026-12 |
| dotfiles next release | P0, P1 | P0.4, P1.8 | No | Architecture | 2026-12 |
| Each repository's next release | P1 | P1.4 | No | Architecture | rolling |
| pipelines 0.0.8 | P2 | P2.2 | No (opt-in) | Verification | after AgtMLS |

**This week:** merge PR #39, #15 and #44; run the release scripts; the
dotfiles switch to copies.

## 8. Risks and Trade-offs

| Risk or Trade-off | Likelihood | Impact | Mitigation | Trigger to Act |
| --- | --- | --- | --- | --- |
| 0.0.23 `--check` fails on every host until the dotfiles copy | High | Medium | Release the dotfiles change with the pin bump | A host reports `[LINKED]` after 0.0.23 |
| The zipapp breaks a packaging channel | Low | Medium | CI installs every package | A red `Packages build and install` |
| A plan's next review passes and turns `make lint` red | Medium | Low | The review date is the gate's intent (AGENTS.md 13.8) | `make lint` fails on the date |
| Caller pull requests wait for releases | Medium | Medium | The audit's C7.L2 shows each one | A caller still on `@main` in January |
| Standards work crowds out product work | Medium | Medium | Nothing beyond the rollout until D7 | New scope with D7 open |

## 9. Not to Build

- **Cut** A hosted audit or GitHub App: needs D7.
- **Cut** The framework's councils, gates and state CLI: the plan and the
  single gate already hold that state.
- **Cut** Moving the portfolio to a GitHub organisation: naming and URL
  costs.
- **Cut** Writing the agent entry files from `standards-sync`: the
  dotfiles own them; `--check` only reports.

**Unchanged and still out of scope:** telemetry from `standards-sync` or
the audit.

## 10. Definition of Done

The plan is complete when:

- every Engineering Scorecard category and every Repository Standard
  category meets its 10/10 bar on the default branch;
- every bar's gate is a required status check;
- the last two releases kept every category (no waivers);
- every claim in the README and docs points to the test or benchmark that
  proves it;
- the ceilings in section 5 are lifted or still recorded with their
  reason.

## 11. Method and Evidence

- **Read:** standards at `880a233` and `feat/v0.0.23`; code-portfolio-compliance
  PR #15; pipelines PR #44; the GitHub, Scorecard, PyPI, AUR and Repology
  APIs; `~/Code` and the dotfiles target on the CachyOS host; all on
  2026-12-16.
- **Not done:** `brew`, `nix-build`, rpm, deb and Arch builds and Atheris
  run in CI only; the Mac host was not checked by this session (the
  dotfiles-m1 session reports one drift there); the workspace audit
  covers 274 local repositories, not the 369 of plan 4.

| Command | Result | Date |
| --- | --- | --- |
| `make check` (standards, `feat/v0.0.23`) | all gates passed, 155 tests, 99% | 2026-12-16 |
| `make bench` | 36 ms and 32 ms, 18.4 MiB; budgets 150 ms, 48 MiB | 2026-12-16 |
| `standards-sync --check` (0.0.23 build) | 8 `[LINKED]` in `~/Code` | 2026-12-16 |
| `python3 tools/audit_compliance.py` (PR #15) | 274 repositories: L0 182, L1 86, L2 6, L3 0 | 2026-12-16 |
| Same, on a clone of `feat/v0.0.23` | standards L3, 21 of 21 signals, plan check passes | 2026-12-16 |
| Same, PR #15 at `35e842f`, workspace | L0 182, L1 85, L2 7, L3 0; code-portfolio-compliance L1, 15 of 24 (only C5.L2 fails at L2) | 2026-12-16 |
| `gh search code 'sebastienrousseau/pipelines/.github/workflows'` | 68 files; 39 non-SHA references on default branches (26 workflow, 13 docs) in 16 repositories | 2026-12-16 |
| `gh api repos/.../rulesets` | active on all three | 2026-12-16 |

## 12. Family Members

| Repository | Role | Latest Release | Plan Coverage |
| --- | --- | --- | --- |
| `sebastienrousseau/standards` | Lead: the standard files, `standards-sync`, the plan linter | v0.0.22 (2026-12-16) | This plan |
| `sebastienrousseau/code-portfolio-compliance` | The audit | v0.0.5 (2026-12-06) | This plan |
| `sebastienrousseau/pipelines` | Reusable workflows | v0.0.6 (2026-12-02) | This plan |

## 13. Sources

Repository facts read on 2026-12-16 at the commits above with git, gh,
uv and the repositories' own gates.

- Verified OpenSSF Scorecard API, <https://api.securityscorecards.dev>,
  2026-12-16.
- Verified AUR RPC, <https://aur.archlinux.org/rpc/v5/info?arg[]=standards-sync>,
  2026-12-16.
- Verified Repology API, <https://repology.org/api/v1/project/standards-sync>,
  2026-12-16.
- Verified PyPI, <https://pypi.org/project/standards-sync/0.0.22/>,
  2026-12-16.
- Read `UnpaidAttention/claude-code-ultimate-sdlc-framework` at `fce9658`,
  2026-12-03.
- Unverified a `gate-loosening` audit in AgtMLS: v0.0.35 has none.

## 14. Plan History

| Plan Version | Date | Change |
| --- | --- | --- |
| 5 | 2026-12-16 | Re-scored from fresh evidence; first repository copy (`docs/IMPLEMENTATION-PLAN.md`); D1, D3, D4, D5, D8 to D16 made; F31 to F47; P0.10 to P0.14, P1.9 to P1.12 added |
| 4 | 2026-12-09 | Reformatted to the v0.0.19 template, not re-verified |
| 3 | 2026-12-06 | v0.0.17 built; F27 to F30; WP-S18 to WP-S21 |
| 2 | 2026-12-03 | Framework review: F22 to F26, D8, M6 |
| 1 | 2026-11-29 | First plan |
