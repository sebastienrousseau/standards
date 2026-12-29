<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

<p align="center">
  <img src="https://cloudcdn.pro/standards/v1/logos/standards.svg" alt="standards logo" width="128" />
</p>

<h1 align="center">standards</h1>

<p align="center">
  The rules every repository by Sebastien Rousseau follows, and the command that keeps every copy of them identical.
</p>

<p align="center">
  <a href="https://github.com/sebastienrousseau/standards/actions"><img src="https://img.shields.io/github/actions/workflow/status/sebastienrousseau/standards/ci.yml?style=for-the-badge&logo=github" alt="Build" height="28" /></a>
  <a href="https://pypi.org/project/standards-sync/"><img src="https://img.shields.io/pypi/v/standards-sync?style=for-the-badge&color=fc8d62&logo=python" alt="Registry" height="28" /></a>
  <a href="https://sebastienrousseau.com/standards/"><img src="https://img.shields.io/badge/docs-manual-blue?style=for-the-badge&labelColor=555555&logo=materialformkdocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/sebastienrousseau/standards"><img src="https://img.shields.io/ossf-scorecard/github.com/sebastienrousseau/standards?style=for-the-badge&label=OpenSSF%20Scorecard&logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="#license"><img src="https://img.shields.io/badge/license-Apache--2.0%20OR%20MIT-blue.svg?style=for-the-badge" alt="License: Apache-2.0 OR MIT" height="28" /></a>
  <a href="https://github.com/sebastienrousseau/standards/blob/main/docs/POLICIES.md"><img src="https://img.shields.io/badge/Python-3.9%2B-93450a.svg?style=for-the-badge&logo=python" alt="Python 3.9 or later" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/standards/v1/images/demo-0.0.19.gif" alt="standards-sync pushing the nine standards to a target, keeping a file edited there instead of overwriting it, and showing the drift with --check" width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install): from PyPI, `make install`, or the dotfiles
- [Requirements](#requirements): toolchain floor, platforms
- [Quick Start](#quick-start): push the standards to a scratch directory and check them

**The standards ecosystem**

- [The standards ecosystem](#the-standards-ecosystem): the nine standards, standards-sync, the dotfiles, the compliance audit

**Library reference**

- [Capabilities at a glance](#capabilities-at-a-glance): the current surface by theme
- [Ecosystem comparison](#ecosystem-comparison): why there is none
- [Benchmarks](#benchmarks): why there are none
- [Features](#features): what each part does
- [Configuration](#configuration): environment variables
- [Examples](#examples): common tasks

**Operational**

- [When not to use standards](#when-not-to-use-standards): limitations
- [Development](#development): make targets, fuzzing, CI
- [Security](#security): guarantees and compliance
- [Documentation](#documentation): all reference docs
- [Stability guarantees](#stability-guarantees): SemVer axis, output stability, minimum toolchain discipline
- [License](#license)

---

## Install

### As a Python library

```bash
uv tool install standards-sync      # or: pipx install standards-sync
```

This installs the `standards-sync` command from
[PyPI](https://pypi.org/project/standards-sync/); its functions are
importable as `standards_sync`. The upload is made by trusted publishing
and carries build provenance ([Verifying releases](docs/VERIFYING.md)).

From a clone, with the manpage and bash, zsh and fish completions:

```bash
make PREFIX="$HOME/.local" install
```

With Homebrew, or from the AUR on Arch:

```bash
brew install sebastienrousseau/tap/standards-sync
yay -S standards-sync               # or any AUR helper
```

Each [release](https://github.com/sebastienrousseau/standards/releases)
also carries a `.deb` and a `.rpm`, and the recipes for Arch (AUR),
Homebrew and Nix; [docs/packaging.md](docs/packaging.md) lists them.
[Repology](https://repology.org/project/standards-sync/versions) tracks
where it is packaged.

The [dotfiles](https://github.com/sebastienrousseau/dotfiles) also install
it as `~/.local/bin/standards-sync`. From 0.0.23, `~/Code` holds copies of
the latest release, not links into a clone: `standards-sync --check`
reports a link as `[LINKED]` and `--push` replaces it
([ADR 0007](docs/adr/0007-released-copies-not-links.md)).

---

## Requirements

| Requirement | Version | Why |
| :--- | :--- | :--- |
| Python | 3.9 or later | the minimum toolchain is the macOS system `python3`; see the policy in [docs/POLICIES.md](docs/POLICIES.md) |
| git | any | to tell a published version of a file from an edit |
| OS | macOS, Linux | tested on both in CI |

---

## Quick Start

```bash
make PREFIX="$HOME/.local" install
export PATH="$HOME/.local/bin:$PATH"
export STANDARDS_REPO="$PWD" STANDARDS_TARGETS="$PWD/build/quickstart"
standards-sync --push     # copy the nine standards to the scratch directory
standards-sync --check    # every file [OK]
```

Run from a clone, this installs the command and tries it on a scratch
directory, leaving `~/Code` and the dotfiles alone. Unset
`STANDARDS_TARGETS` to work on the real targets. CI runs this block as
written.

---

## The standards ecosystem

The standards are edited here, carried to every machine by the dotfiles,
and measured across the portfolio by the compliance audit.

| Component | Purpose | Use case |
| :--- | :--- | :--- |
| [`AGENTS.md`](AGENTS.md) | Invariants for AI-assisted and human work | Read before changing any repository |
| [`GEMINI.md`](GEMINI.md) | Pointer file for Gemini and other agents | Loaded at the start of an agent session |
| [`REPO-STANDARD.md`](REPO-STANDARD.md) | The eight-category scorecard and its phases | Rating and raising a repository |
| [`README-TEMPLATE.md`](README-TEMPLATE.md) | The layout of every primary README | Writing or checking a README |
| [`PR-TEMPLATE.md`](PR-TEMPLATE.md) | The shape of every pull request description | Opening a pull request |
| [`IMPLEMENTATION-PLAN-TEMPLATE.md`](IMPLEMENTATION-PLAN-TEMPLATE.md) | The title, sections, two scorecards, labels and tone of every `<repo> - Plan` | Planning a repository's path to 10/10 |
| [`MCP-SERVER-STANDARD.md`](MCP-SERVER-STANDARD.md) | What counts as an MCP server, its glama.json, badge, Glama listing, tools and checks | Adding or auditing an MCP server |
| [`WEBSITE-STANDARD.md`](WEBSITE-STANDARD.md) | Hosting, Cloudflare zone, build, SEO and checks for every website, and the per-site runbook | Launching or auditing a website |
| [`DIAGRAM-STANDARD.md`](DIAGRAM-STANDARD.md) | MermaidJS diagram types, golden-ratio balance, vector icon tiles, WCAG 2.2 AAA light/dark contrast, figure legends and acronym glossaries | Authoring or reviewing any diagram |
| `standards-sync` | Keeps every copy identical without losing an edit | `~/Code` and dotfiles upkeep |
| [dotfiles](https://github.com/sebastienrousseau/dotfiles) | Installs the command, links `~/Code` here | A new machine |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| Standards | Nine canonical files, released together | Stable |
| Sync | Drift check with diffs | Stable |
| Sync | Push that keeps edits made in place | Stable |
| Sync | Pull that adopts a `~/Code` edit | Stable |
| Sync | Git hooks that push on commit and merge | Stable |
| Tooling | Manpage and completions from the parser | Stable |

---

## Ecosystem comparison

This section does not apply: the repository is one portfolio's
governance, not a product with alternatives, and no comparison is claimed.

---

## Benchmarks

`make bench` (`scripts/bench.py`) runs `standards-sync --check`, which
the git hooks run on every commit, and the plan linter on a fixture of the
nine standard files and two targets: two untimed warm-up runs, then ten
timed runs each. It fails when the fastest timed run or the peak memory of
any run passes its budget; noise on a shared runner only adds time, so the
fastest run is the steadiest measure. CI runs it on Linux and macOS for
every Python version in the test matrix.

| Command | Median, measured | Peak memory, measured | Budget |
| :--- | :--- | :--- | :--- |
| `standards-sync --check` | 36 ms | 18.4 MiB | 150 ms, 48 MiB |
| `scripts/check_plan.py` | 32 ms | 18.4 MiB | 150 ms, 48 MiB |

Measured on 2026-12-16 on a Linux x86-64 laptop with Python 3.13, as the
median of ten runs; most of the time is interpreter start-up. On 2026-12-18
on an Apple silicon Mac the fastest of ten runs after the warm-up was 54 to
60 ms and 27 to 34 ms, at 26.0 and 22.9 MiB.

---

## Features

- **One source.** A rule changes here, in a pull request, and nowhere else.
- **Safe push.** A target file is overwritten only if it is missing,
  identical, or a version this repository committed. An edit made in
  place is kept and named, and the push exits 1.
- **Released copies.** The copies hold the latest release, read from
  the newest `v*` tag of the source clone, not its working tree;
  `--ref WORKTREE` tries unreleased text. A target file that is a link is
  `[LINKED]` drift, and a push replaces it with a copy.
- **Agents pointed at the standards.** `--check` reports an agent's
  entry file (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`,
  `~/.gemini/GEMINI.md`) that exists but does not lead to `AGENTS.md` as
  `[UNLINKED]` drift. It never writes them; the dotfiles do.
- **Pull.** An edit made in `~/Code` is adopted, then pushed to the
  dotfiles copies.
- **Checks that bind this repository too.** CI holds the README to
  `README-TEMPLATE.md`, the GitHub PR template to `PR-TEMPLATE.md`, and
  every function to the complexity ceilings of `AGENTS.md`.

---

## Configuration

| Variable | Effect |
| :--- | :--- |
| `STANDARDS_REPO` | The source directory; when set, the only one, and an error if it does not hold the standards |
| `STANDARDS_TARGETS` | Target directories, separated by `:`, replacing the defaults |

Without them, the source is found from the script's location or under
`~/Code`, and the targets are `~/Code` and the dotfiles copies that exist
(`~/Code` alone where mise installed the dotfiles).
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) lists the exact order.

---

## Examples

```bash
standards-sync --check          # what differs from the latest release, with diffs; changes nothing
standards-sync --check -q       # one warning line, or silence
standards-sync --push           # bring every copy up to date
standards-sync --push --force   # also overwrite files edited in place
standards-sync --pull           # adopt an edit made in ~/Code
standards-sync --push --ref WORKTREE  # push unreleased text from the working tree
standards-sync --install-hooks  # push the latest release after every commit and merge here
```

---

## When not to use standards

- The default targets are one workspace's layout (`~/Code`, chezmoi
  dotfiles). Elsewhere, set `STANDARDS_TARGETS`.
- It syncs exactly nine files. It is not a general file synchroniser.
- The rules are opinionated (`0.0.x` versioning, one release pull
  request, signed-off commits). Adopt them knowingly.
- Windows is not tested.

---

## Development

```bash
uv sync --frozen
make check        # every gate CI runs
make help         # every task
```

`make check` runs ruff, the complexity ceilings, codespell, REUSE,
markdownlint, actionlint, the tests at 95 percent branch coverage, the
property-based fuzz corpus, the strict manual build, the API breakage
check, pip-audit and a reproducible-build comparison. See
[DEVELOPMENT.md](DEVELOPMENT.md).

---

## Security

`standards-sync` writes only the nine standard files, into the targets it
lists, and git hooks into this checkout. Commits and tags are signed
(`KEYS.asc`), every Action is pinned by SHA, dependencies are locked and
audited on every push, and releases carry checksums, an SBOM and build
provenance. CodeQL, secret scanning and the OpenSSF Scorecard run on
`main`.

The project holds the
[OpenSSF Best Practices passing badge](https://www.bestpractices.dev/projects/17104).

Report vulnerabilities according to [`SECURITY.md`](SECURITY.md).

---

## Documentation

- [User manual](https://sebastienrousseau.com/standards/): the standards and `standards-sync`
- `man standards-sync`, after `make install`
- [DEVELOPMENT.md](DEVELOPMENT.md): tools, the gate, tests, releases
- [ROADMAP.md](ROADMAP.md) and [GOVERNANCE.md](GOVERNANCE.md): plans, roles and decisions
- [docs/ASSURANCE.md](docs/ASSURANCE.md): the security assurance case
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and the [decision records](docs/adr/index.md)
- [CHANGELOG.md](CHANGELOG.md)

---

## Stability guarantees

Versions rise by `0.0.1` per release ([`AGENTS.md`](AGENTS.md) section 3).
For `standards-sync`, the options, exit status, status words and
environment variables are the contract, and a push never overwrites an
edit made in place without `--force`: changing any of these is breaking,
even with no option renamed. The public Python API is checked against the
last release in CI. The minimum toolchain is Python 3.9 and rises only
with the macOS system Python. Details in
[docs/POLICIES.md](docs/POLICIES.md).

---

## License

Dual-licensed under either:

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE) or <https://www.apache.org/licenses/LICENSE-2.0>)
- MIT License ([LICENSE-MIT](LICENSE-MIT) or <https://spdx.org/licenses/MIT.html>)

at your option.

Copyright &copy; 2026 <a href="https://sebastienrousseau.com/" rel="author">Sebastien Rousseau</a>.
