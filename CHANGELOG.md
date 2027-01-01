<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Changelog

All notable changes to Standards are recorded here, in the form of
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow
[AGENTS.md](AGENTS.md) section 3.

## [Unreleased]

## [0.0.39] - 2026-12-31

### Added

- `AGENTS.md` section 4, "One Approval for Each Batch": the human approves
  signing once for a batch of commits. The agent prepares all of them first,
  signs only those, and never weakens the protection of the key. Where the key
  cannot stay unlocked, the agent says first how many approvals it needs. Only
  a commit that updates dependencies may be signed by GitHub instead, through
  its API and a pull request.
- `AGENTS.md` section 17.1, "Colour": text at 7:1 in light and in dark, borders
  and signs at 3:1, one meaning for each colour, never colour alone, and one
  source for all programs of a family. It follows Apple's guidelines and
  WCAG 2.2 at level AAA. `check_docs.py` fails if the section loses a rule.

## [0.0.38] - 2026-12-31

### Changed

- `AGENTS.md` section 10.1: a session's name begins with the code of its AI
  tool, or `MASTER` for the human's own, then the repository, and a role for a
  second session: `CLA-pain001-review`. Section 10.1.1 has the grammar, the
  limit of 24 characters, the codes and the roles, and asks scripts for exact
  names. A session that runs under its old name keeps it until it ends.

## [0.0.37] - 2026-12-31

### Added

- `AGENTS.md` section 6.4, "Every program has a manual page": each program that
  a repository installs, in every language, servers and apps included, comes
  with a page. It is generated from the command line's definition; where there
  is none, a test compares the page with `--help`. `REPO-STANDARD.md` points to
  it, and `check_docs.py` fails if the section loses the rule.

## [0.0.36] - 2026-12-30

### Added

- `AGENTS.md` section 6.3, "Every crate root forbids unsafe code and asks for
  documentation": `#![forbid(unsafe_code)]` and `#![warn(missing_docs)]` stand
  in every Rust crate root, those of tests, benches, examples and fuzz targets
  included. `REPO-STANDARD.md` points to it, and `check_docs.py` fails if the
  section loses either line.

## [0.0.35] - 2026-12-30

### Added

- `AGENTS.md` section 6.2, "The minimum Rust version is Debian Stable's":
  `rust-version` in every Rust repository is that of the `rustc` in Debian
  Stable, 1.85 today, and one CI job builds and tests with exactly that
  compiler. It moves when Debian releases a new Stable. `REPO-STANDARD.md`
  points to it, and `check_docs.py` fails if the section loses the rule.

## [0.0.34] - 2026-12-30

### Added

- `docs/PLANS.md` lists the PumkinRaidApp plan, which covers the game and
  its three Swift packages.

## [0.0.33] - 2026-12-30

### Added

- `AGENTS.md` section 10.4, "No more work at once than the machine can
  bear": an agent looks at the open sessions, free memory and load before a
  local model, a full test run, a build or a subagent. How many run at once
  follows from the processor, the memory and the graphics chip of the
  computer, and from what is free on it now. An agent pauses its own job when the machine is short, and never
  stops the work of another session. `GEMINI.md` points to it, and
  `check_docs.py` fails if the section loses a rule.

### Changed

- `docs/PLANS.md` counts `xmlschema` under the oxml plan, which already
  lists it as a member.

## [0.0.32] - 2026-12-30

### Added

- `AGENTS.md` section 19, "Products People Love", after the design
  philosophy that Steve Jobs brought to Apple: experience before
  technology, design is how it works, say no, the software decides, own
  the whole journey, and no wait that could be removed. Every new screen,
  flow, command and public text is reviewed in three answers: what is in
  the way, what to cut, and the detail that makes it. Simple never means
  that consent, danger or cost is kept from the person. `GEMINI.md` points
  to it, and `check_docs.py` fails if the section loses a rule.

### Fixed

- `scripts/check_names.py` read QML wrongly in two ways. A test with the
  prefix `test_` that QML asks for was told to use the case of the language,
  and so was a handler such as `on_ReadyChanged`, whose name QML makes from
  its signal. The prefix is now left out of the case, and a handler keeps
  its name.

## [0.0.31] - 2026-12-29

### Added

- `AGENTS.md` section 18, "Names: Functions and Tests", after what Apple
  publishes for Swift and applied to every language: the form of a function
  name says whether it returns, answers, changes or makes something, and a
  test name is a statement that is true or false, unique in the repository.
- `scripts/check_names.py` checks what a program can check of it, in
  Python, Rust, Swift, Go, QML, JavaScript, TypeScript and shell. It needs
  the standard library only, so any repository can copy it.

### Changed

- The tests of this repository have names in that form. `get_target_dirs`
  is called `target_dirs`; the old name stays for now and is deprecated.

## [0.0.30] - 2026-12-29

### Fixed

- `standards-sync --push` updates a file that holds an earlier release, also
  when the checkout has only fetched the tags. It called such a file "edited
  here" and kept it, so a machine that updates at night stayed on the
  release it had.

## [0.0.29] - 2026-12-29

### Added

- `AGENTS.md` section 17, "Quality: Attention to Every Detail": start from
  the person, test every state they can be in (fresh, upgraded, again,
  interrupted, offline, unattended, refused), look at the result, let
  nothing fail in silence, and repair the process with each fault. A
  release with a known fault waits. The Definition of Done, `GEMINI.md`,
  the implementation plan template and the pull request template point to
  it or ask for its evidence, and `check_docs.py` fails if it loses a rule.

### Fixed

- Where mise installed the dotfiles, a clone of them is no longer a target:
  `--check` reported drift in a folder that nothing uses, in every new
  shell, and `--push` changed files in it.
- The git hooks of `--install-hooks` write to `~/Code` alone. A pull of the
  standards left changed files in the dotfiles clones, which stopped their
  next sync. Run `standards-sync --install-hooks` once to replace old hooks.

## [0.0.28] - 2026-12-29

### Added

- `AGENTS.md` section 10.1, rule 8: a session always acknowledges an
  instruction, request or handover from another agent session, as soon as
  it reads it and before it starts the work.
- `AGENTS.md` section 10.3: an agent asks the human only with a form they
  can answer by tapping, never in the text of a reply. One decision per
  question, ready answers with the recommended one first, and room for
  feedback. No answer is not a yes. `GEMINI.md` and the implementation
  plan template point to it, and `check_docs.py` fails if 10.3 loses a
  rule.

## [0.0.27] - 2026-12-26

### Added

- `DIAGRAM-STANDARD.md` (synced as the ninth canonical standard file by
  `standards-sync` and linked from `AGENTS.md` section 16, `GEMINI.md`,
  and `WEBSITE-STANDARD.md` section 4): mandatory MermaidJS diagram
  standard for all `sebastienrousseau` and `beonux` repositories requiring
  data-matched Mermaid diagram types, golden-ratio balance, crisp vector
  icon tiles via safe DOM APIs, tinted parent containers with zero dashed
  borders, strict WCAG 2.2 AAA contrast in both light and dark modes, and
  semantic figure captions with color/connector legends and academic
  acronym and unit glossaries.

## [0.0.26] - 2026-12-24

### Changed

- `AGENTS.md` section 2: full mutation campaigns are left to CI wherever
  CI runs them. Locally, an agent tests one package at a time with at most
  two workers. It used to tell agents to run `make mutation` locally.
- `REPO-STANDARD.md` section 6: mutation testing defaults to two workers
  locally and four in CI, never hard-coded; `MUTATION_WORKERS` overrides
  both.

### Fixed

- `docs/PLANS.md` links the beonux plan's lead repository at its new home,
  `beonux/beonux-src`; the old link's 404 failed the link check.

## [0.0.25] - 2026-12-19

### Fixed

- `scripts/bench.py` no longer fails on runner noise: it makes two untimed
  warm-up runs, then judges the fastest of ten timed runs against the
  unchanged 150 ms budget, in place of the median. The median failed on
  macOS runners at 151 and 167 ms while the same commit measured 64 ms.
- `docs/PLANS.md` no longer links `AudioWaveLib` and `GameEngineLib`, which
  left GitHub on 2026-12-19; their 404s failed the link check on `main`.

## [0.0.24] - 2026-12-18

### Added

- `WEBSITE-STANDARD.md` section 4: every new article carries at least one
  Mermaid diagram that supports its argument, as a fenced `mermaid` block
  with translated labels in every locale, readable in light and dark mode
  under the site's CSP. Each site's build fails a new article without one.
  The runbook checklist gains the matching item.
- `WEBSITE-STANDARD.md` section 2 takes in what the old Cloudflare zone
  checklist for GitHub Pages had and the standard did not: redirect-only
  hostnames, mail-domain SPF and DMARC, DMARC Management, registrar lock,
  Encrypted Client Hello and post-quantum key agreement, the Rust crate
  docs redirect, no legacy Page Rules, three more security headers and
  the Managed Transforms, concrete cache, WAF and rate-limit values,
  URL Normalization, and a Speed group (zstd, Speed Brain, Early Hints,
  HTTP/3; Rocket Loader and Cloudflare Fonts off). Section 7 gains crate
  docs, WAF, compression and asset-cache checks, and the runbook the
  matching items.

### Changed

- Websites are served from Cloudflare Workers only: GitHub holds the
  source, and GitHub Pages is no longer kept as a fallback origin
  (`WEBSITE-STANDARD.md` section 1 and runbook, `AGENTS.md` section 14).

### Removed

- `docs.yml`, the GitHub Pages deploy of the manual. The manual has been
  served by its Worker on `sebastienrousseau.com/standards/` since
  0.0.23, and GitHub Pages is switched off for this repository.

### Fixed

- The release notes list the SHA-256 of every asset the release attaches.
  `scripts/release.py notes` now hashes the release directory
  (`--assets DIR`, replacing `--sums FILE`), so `SHA256SUMS` and its
  Sigstore bundle are listed too; 0.0.23 shipped without those two lines,
  added to its live notes by hand. The publish audit fails when an asset
  has no checksum line.
- The manual uses system fonts (`theme.font: false`) instead of loading
  them from Google Fonts, which sent every reader's address to Google and
  which the site's Content-Security-Policy (pipelines 0.0.8) blocks.
- The manual's deploy pins pipelines v0.0.8 (`bc5f32f`), which gives it
  a Content-Security-Policy, with `inline-styles: true` for the search.

## [0.0.23] - 2026-12-17

### Added

- `standards-sync --ref REF` reads the standards at a tag or commit of
  the source; `--ref WORKTREE` reads its working tree, for maintainers
  trying unreleased text. An unknown revision is an error.
- `standards-sync --check` reads the agents' user-level entry files
  (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`)
  and reports one that exists but does not point to `AGENTS.md` as
  `[UNLINKED]` drift (AGENTS.md section 10.2, finding F28). A missing
  file is not drift. `standards-sync` never writes these files; the
  dotfiles own them.
- `scripts/check_plan.py`: a standard-library linter for implementation
  plans (decision D3). It checks the title against the Baseline field, the
  14 sections in order, the As of and Next review dates, the em dash
  rule, the Mark, State, Severity and Provenance labels, the chain from
  finding to plan item to release map and decision, both scorecards and
  their averages, and the depth that `.compliance.yml` criticality asks
  for. `make lint` runs it on `docs/IMPLEMENTATION-PLAN.md`.
- Plan depth follows criticality (decision D8): an incubator writes
  sections 1, 2, 6, 10 and 11 in full, a standard plan every section, and
  a core plan also links the ADR for every decision made. The template and
  `AGENTS.md` section 13 (rules 9 and 10) say so.
- `make bench` (`scripts/bench.py`): time and memory budgets for
  `standards-sync --check`, which the git hooks run on every commit, and
  for the plan linter. Measured at 36 ms and 32 ms, 18.4 MiB each, on
  2026-12-16; the budgets are 150 ms and 48 MiB. CI runs it on every operating system
  and Python version in the test matrix.
- `docs/IMPLEMENTATION-PLAN.md`: this repository's own plan (AGENTS.md
  13.1), which `make lint` checks. `code-portfolio-compliance` and
  `pipelines` are members of it (`docs/PLANS.md`).
- The manual also deploys to Cloudflare Workers static assets on the
  route `sebastienrousseau.com/standards/*` (`docs-workers.yml`,
  `make docs-workers`, owner decision D15), so its address does not
  change. GitHub Pages stays the fallback for one release
  (`WEBSITE-STANDARD.md` section 1). The deploy runs from `main` once
  the owner adds the Cloudflare secrets.

### Changed

- The copies hold the latest release, not the clone's working tree
  (ADR 0007, owner decision D1). When the source is a git clone with a
  `v*` tag, `--check` and `--push` read the standard files from the
  newest one, so the `post-commit` and `post-merge` hooks now push only
  released text. Without git or a tag, the working tree is read as
  before. Whether a target holds a published version is still decided
  from the whole history (ADR 0003).
- `--check` reports a target file that is a symbolic link as
  `[LINKED] <file> -> <link target> (not a released copy)` and counts it
  as drift, so it exits 1 where it used to report `[OK]`: a link into
  the clone showed whatever branch was checked out.
- `--push` replaces a target file that is a symbolic link, the link
  itself and not the file it points to, with a regular file holding the
  released text, and says so. It used to leave a link into the source
  alone and write through a link to anywhere else.
- `standards-sync` is now the package `standards_sync` (`src/`), split
  from `scripts/sync.py` with no change in behaviour, since that file had
  reached the 500-line ceiling (ADR 0006). Every public name is still
  importable from `standards_sync`. `make install`, the release's
  `standards-sync` asset and the distribution packages install one
  executable file, a zipapp of the package built with the standard
  library (`make zipapp`), byte-identical across builds of one commit.

### Fixed

- `.github/releases/v0.0.22.md`: the second highlight said `--push`
  stopped spreading old copies; it never did. It kept stale copies, and
  now updates them.

## [0.0.22] - 2026-12-16

### Fixed

- `standards-sync` looks for the standards clone at
  `~/Code/Public/Python/standards`, where the repository lives, instead
  of `~/Code/Public/Other/standards`. On a host whose `~/Code` holds
  plain copies rather than links into the clone, it took `~/Code` as
  its source: with no git history there it could not recognise a
  published version, so `--check` reported the clone's newer files as
  drift and `--push` kept stale copies.

## [0.0.21] - 2026-12-16

### Changed

- Upgrade markdownlint-cli2 from 0.24.1 to 0.24.2 (markdownlint 0.42.2),
  the Nix installer action from 32.1.0 to 32.1.1, and the CodeQL SARIF
  upload action from 4.39.6 to 4.39.7. Both actions remain pinned by
  commit SHA; the Markdown linter keeps the same 88 package names.

### Fixed

- The terminal-colour test clears inherited `NO_COLOR` before checking
  coloured output, then sets it to verify plain output. The suite now
  works when the calling shell has `NO_COLOR` set.
- The roadmap no longer lists distribution packages as unplanned;
  `make pkg` and CI already build them.

## [0.0.20] - 2026-12-10

### Fixed

- `WEBSITE-STANDARD.md` section 7: the 404 check follows redirects and
  passes on `404` after at most one. Rule 4 (trailing slash) cannot tell
  a directory from a missing page, so on every site that has it a
  missing path answers 301 to its slash form, then 404; the check asked
  for a bare `404` and failed on every such site.

## [0.0.19] - 2026-12-10

### Changed

- Implementation plans follow one shape, modelled on the draft audit:
  `IMPLEMENTATION-PLAN-TEMPLATE.md` is rewritten. The title is exactly
  `<repo> - Plan` (was `<Project> Implementation Plan`), headings are
  numbered Title Case, and the 14 sections run Status, Decisions,
  Snapshot, Commercial Lens, Scored Audit, Findings, The Plan, Risks and
  Trade-offs, Not to Build, Definition of Done, Method and Evidence,
  Family Members, Sources and Plan History.
- Plans carry two scorecards on one 0 to 10 scale: the Engineering
  Scorecard (Architecture and Features, Performance and Resources,
  Security and Supply Chain, Verification and Reliability, Product, DX
  and Observability), drawn as bars in the header, and the eight
  `REPO-STANDARD.md` categories in section 5. Every score names who
  scored it and when.
- Plan items are marked Kept, Modified, Added or Cut against the previous
  plan and carry a Title Case state (Done, Partial, Next, Open, Blocked,
  Dropped); findings carry a severity and a provenance (Verified, Read,
  Claimed, Inferred, Unverified).
- One plan per product family, in the lead repository; `AGENTS.md`
  section 13 says so and adds an alphabetical index of every plan and
  public repository, `docs/PLANS.md`.

### Added

- `docs/templates/implementation-plan.html`: the rendering every
  `<repo> - Plan` artifact uses, with the scorecard bars, the section
  links and the label pills.

- `README-TEMPLATE.md` loads the demo GIF from cloudcdn.pro,
  `https://cloudcdn.pro/{{CDN_PROJECT}}/v1/images/demo-{{DEMO_VERSION}}.gif`,
  instead of `raw.githubusercontent.com`. Its header comment says every
  image, the logo included, comes only from cloudcdn.pro, never from
  `raw.githubusercontent.com` or a path in the repository, and defines
  two new placeholders: `{{CDN_PROJECT}}`, the project's folder on
  cloudcdn.pro (normally the repository name), and `{{DEMO_VERSION}}`,
  the version of the release that published the demo shown.
- A published image is immutable: cloudcdn.pro caches it for up to a
  year, so a changed logo, demo or screenshot is published under a new
  name carrying the version of the release that ships it, and the
  README points at that name. `.github/demo.gif` stays the source
  `make demo` renders. The template's header and `AGENTS.md` section
  7.1.1 both say so.
- This repository's README loads its logo and demo from
  `cloudcdn.pro/standards/v1/` (`logos/standards.svg` and
  `images/demo-0.0.19.gif`), which `sebastienrousseau/cloudcdn.pro`
  serves since its 0.0.34 release.

### Fixed

- `standards-sync` installed outside the clone finds the clone that
  `~/Code`'s standards link to, wherever the dotfiles put it
  (`standards_repo`). It took `~/Code` itself before, so
  `--install-hooks` failed: `~/Code` has no `.git`.

## [0.0.18] - 2026-12-07

### Fixed

- `AGENTS.md` section 10.1.1: replaced the hardcoded `/Users/seb/Code/Public/Python/pain001/` example with `~/Code/Public/Python/pain001/` so the standard stays portable across macOS and Linux and passes downstream path-hygiene hooks when mirrored by `standards-sync`.

## [0.0.17] - 2026-12-06

### Added

- `AGENTS.md` section 10.2, every agent runs the standards: each agent's
  instruction file leads to `AGENTS.md` (a `CLAUDE.md` imports it, since
  Claude Code reads a project's `AGENTS.md` only without one); every agent
  runs with the policy hook (`dot cli hook install`); one gate and an
  `Assisted-by: <agent>:<model>` trailer for every agent; and a parity
  table of the agents allowed (Claude Code, Codex, Antigravity `agy`,
  Gemini CLI), each cell checked against the agent's own binary or help.
  `check_docs.py` fails if 10.1 or 10.2 loses a rule.
- `AGENTS.md` 1.6 names every way a check gets weakened besides feeding a
  list (a test skipped or deleted, an assertion changed to match wrong
  output, a threshold lowered, a strict mode loosened, a check disabled or
  commented out); sections 2 and 9 put a failure down to existing code
  only with the commit that introduced it; 10.9 says what a recorded
  lesson must carry (the human's reason, no relaxed invariant, two
  repositories or sessions before it changes the shared standard).
  `check_docs.py` fails if any of these goes missing. The ideas come from
  `UnpaidAttention/claude-code-ultimate-sdlc-framework` (MIT), re-written
  in these standards' words.
- `AGENTS.md` section 10.1, one named session per repository: every agent
  session (Claude Code, Codex, `agy`, Gemini CLI or any other) runs in a
  tmux session named after its repository's directory
  (`tmux new-session -A -s <name>`), names itself the same where the agent
  can (`/rename <name>` in Claude Code), keeps remote access on
  (`/remote-control`), and hands work for another
  repository to the session named after it; a handover is a request,
  never a permission.
- `MCP-SERVER-STANDARD.md`, the eighth standard: which repositories
  count as MCP servers whatever their name, the `glama.json` shape and
  README badge each carries, the Glama listing (the Glama AI GitHub App,
  claim, related servers, build configuration by language,
  Auto-Release), how tools are written (25 or fewer, descriptions that
  name siblings, annotations and output schemas), the maintenance and
  discovery signals Glama shows, and a table of live checks. Part 2 is
  the per-server checklist. Distilled from the audit of the 21 listed
  servers and the 9 unlisted ones.
- `AGENTS.md` section 15, MCP servers: every server listed, grade A on
  the live listing, listing and access changes left to the owner.
  `standards-sync`, the docs site, `GEMINI.md`, `REUSE.toml` and the em
  dash gate carry the new file.
- `README-TEMPLATE.md` gains the Glama badge, last in the badge row, for
  MCP server repositories only.
- `IMPLEMENTATION-PLAN-TEMPLATE.md`, the sixth standard: one title form,
  fifteen sections in a fixed order (status, decisions, summary,
  commercial lens, method, findings, scorecard and 10/10 bars, ceilings,
  market, work packages, release map, risks, non-goals, definition of
  done, sources), one 0 to 10 scale, one state vocabulary, one severity
  scale and provenance labels for every claim. Built from a review of 89
  existing plans and audits.
- `AGENTS.md` section 13, implementation plans: one per repository or
  family, sourced in `docs/IMPLEMENTATION-PLAN.md`, status first, evidence
  on every finding, checkable work items, re-verified after 30 days.
- `standards-sync` carries the new file; the docs site, `GEMINI.md` and
  the em dash gate include it.
- `WEBSITE-STANDARD.md`, the seventh standard: how every website is
  hosted (Workers static assets, preview and production Workers, a real
  404), its Cloudflare zone (DNSSEC, mail lockdown, Full (strict), HSTS
  preload, four 301 rules for retired paths, www, `index.html` and the
  trailing slash, one security-headers rule, WAF, rate limit,
  `security.txt`), its build (latest `ssg` from mise, an idempotent
  post-build step), its pages (one canonical URL, title and description
  lengths, one `h1`, `noindex` where due, sitemap, JSON-LD, working
  links), the search consoles, and a table of live checks. Part 2 is the
  per-site runbook, copied to `docs/WEBSITE-RUNBOOK.md`. Distilled from
  the bankingonquantum.com rollout.
- `AGENTS.md` section 14, websites: one runbook per site, done only when
  the live checks pass, zone changes made only on the owner's instruction.
  `standards-sync`, the docs site, `GEMINI.md`, `REUSE.toml` and the em
  dash gate carry the new file.
- `AGENTS.md` section 6.1, fuzzing runs on ClusterFuzzLite: every
  repository that parses untrusted input runs its fuzz targets under
  ClusterFuzzLite on each pull request, falls back to the native engine
  or `fast-check` only where ClusterFuzzLite cannot build the language,
  and replays its corpus in the single gate. ClusterFuzzLite and the
  named engines are approved fuzz-only dependencies. `REPO-STANDARD.md`
  category 6 points to it.

### Changed

- Dependencies: `astral-sh/setup-uv` 10.4.0 to 10.4.2 and
  `actions/setup-node` 7.1.0 to 7.2.0 (Dependabot #27); shtab 1.13.0 to
  1.14.0 in the dev tools (Dependabot #28).
- One scale and no em dashes in the standards: the REPO-STANDARD.md
  rubric defines 0 (nothing exists) and says a category that does not
  apply is n/a, left out of the average, matching the plan template's 0
  to 10; the 24 em dashes in `AGENTS.md` and `REPO-STANDARD.md` are gone,
  and the Makefile's em dash gate covers all eight standard files.
- `KEYS.asc` lists the two Secretive (ECDSA) signing keys registered on
  GitHub, for the MacBook Pro and the MacBook Neo, with the five ed25519
  keys; release tags from 0.0.17 are signed with them.
- AGENTS.md section 4: a branding or signature footer is named as
  boilerplate a commit message or pull request must not carry (a line the
  same on every commit informs no reader, and its `---` makes `git am`
  drop the trailers after it). The `Assisted-by:` trailer is stated as a
  house convention, not the Linux kernel's (the kernel removed it on
  2026-10-14), and is kept to the user's own repositories; forks and
  upstream contributions follow the upstream's policy.

### Fixed

- The count of standard files reads eight everywhere: `README.md` (the
  demo's alt text and the capabilities table), `SECURITY.md`, `ROADMAP.md`
  and `docs/ASSURANCE.md` still said five or seven. `check_docs.py` now
  fails any count in those documents that differs from the files
  `standards-sync` carries.
- `MCP-SERVER-STANDARD.md`: the Go build step installs
  `ca-certificates` with `golang-go`, so `GOTOOLCHAIN=auto` and module
  downloads can verify HTTPS on `debian:trixie-slim`.

## [0.0.16] - 2026-11-27

### Added

- `AGENTS.md` section 11, dependencies at the strict minimum: no new
  third-party dependency of any kind without the human's approval of that
  named dependency; build the capability in-house; cryptographic
  primitives, audited protocol stacks, the toolchain and OS interfaces
  stay dependencies; a CI-enforced dependency baseline that only goes
  down; vendoring is not building it ourselves. Section 1 gains the
  matching invariant, and section 2 makes "adds no dependency" part of
  done.
- `AGENTS.md` section 12, the four principles every change is held to:
  data first, simplicity first, surgical changes, show me the code,
  adapted from the Torvalds doctrine
  (<https://github.com/leopiney/linus-torvalds-skills>).
- `REPO-STANDARD.md` category 7 and `GEMINI.md` point to both.

## [0.0.15] - 2026-11-25

### Added

- `DEPRECATIONS.md` and a dated deprecation policy (`docs/POLICIES.md`):
  a deprecated option or behaviour is listed with its replacement and a
  removal date at least 90 days, and one release, after it was
  deprecated. The two option combinations that warn since 0.0.14 become
  errors no earlier than 2027-02-23.
- `AGENTS.md` section 10 gains two rules: record in a repository's
  `AGENTS.md` what sessions keep rediscovering, and session hooks fail
  open, announce themselves and can be undone.
- ADR 0006: `standards-sync` becomes a package, with a single-file zipapp
  build, in the first change that needs to add to `sync.py`, which
  reached the 500-line file ceiling in 0.0.14.
- `GOVERNANCE.md` lists what a second maintainer is given (repository
  role, signing key, PyPI, AUR, tap and Best Practices access, security
  contact) and the review rule that starts with them.

### Changed

- The Nix expression builds from the PyPI sdist, as nixpkgs expects
  (hatchling, the manpage and completions generated in the build, the
  sync tests run by `pytestCheckHook`), instead of unpacking the release
  tarball. CI builds it the same way.

## [0.0.14] - 2026-11-25

### Changed

- `STANDARDS_REPO`, when set, is the only source. A directory that does
  not hold the standards is now an error (exit 1) instead of a silent
  fall-back to another source; `--install-hooks` had written hooks into
  a repository the user did not name.
- Options that do nothing together (`--check --push`, `--force` with
  `--check`) print a warning on standard error. They will be an error
  in a later release, as `docs/POLICIES.md` requires for a contract
  change.

### Fixed

- `--pull` copied a `~/Code` file that held an earlier published version
  over the newer source, then pushed it to every mirror. Such a file is
  now reported `[STALE]` and not pulled, and the pull exits 1;
  `--pull --force` still adopts it.
- Pushes and pulls wrote each file in place, so an interrupted run could
  leave a half-written standard. Each write now goes to a temporary file
  renamed over the target; links to other files are still written
  through, and read-only files are still refused.

## [0.0.13] - 2026-11-25

### Fixed

- `--push` exited 0 and printed "complete" when a file or a whole target
  could not be written, although 0 means every file was pushed. It now
  exits 1 and says how many files it could not write.
- `--check --quiet` wrote colour escape codes into pipes and files, and
  ignored `NO_COLOR`. The warning is coloured only on a terminal, and
  never when `NO_COLOR` is set.
- `--install-hooks` replaced an existing `post-commit` or `post-merge`
  hook that it had not written. It now keeps such a hook, says so, and
  exits 1; its own hooks are still rewritten.

## [0.0.12] - 2026-11-25

### Added

- `standards-sync` is published in the Homebrew tap
  (`brew install sebastienrousseau/tap/standards-sync`) and on the AUR
  (`standards-sync`), from the 0.0.10 recipes; the README and
  `docs/packaging.md` show how to install from each.

## [0.0.11] - 2026-11-25

### Changed

- Dependencies: the dev container's base image moves from Python 3.13 to
  3.15 (Dependabot #16), and `cachix/install-nix-action`, which builds the
  Nix package in CI, from 31.11.3 to 32.0.0 (Dependabot #17).

## [0.0.10] - 2026-11-25

### Added

- Distribution packages. `make pkg` packs the installed tree as a
  reproducible `standards-sync-<version>-unix.tar.gz` and renders the
  recipes in `pkg/` against it: a Debian package root, an RPM spec, an
  AUR `PKGBUILD` and `.SRCINFO`, a Homebrew formula and a Nix expression.
  CI builds and installs each one (apt on Ubuntu, dnf on Fedora 44,
  pacman on Arch, brew on macOS, nix-build on nixpkgs 26.05), and every
  release attaches the `.deb`, the `.rpm` and the recipes.
- A dependency provenance policy (`docs/POLICIES.md`), enforced by
  `scripts/check_lock.py` in `make lint`: every locked package from PyPI
  with a SHA-256 for every file, and every `uv` call in the Makefiles and
  workflows frozen to the lock.

### Changed

- The dev container's base image is pinned by digest, in
  `.devcontainer/Dockerfile`, which Dependabot now updates.

## [0.0.9] - 2026-11-25

### Changed

- The README installs `standards-sync` from PyPI, where 0.0.8 is the
  first release, and its registry badge shows the PyPI version.
- `docs/VERIFYING.md` shows how to verify a PyPI file's attestation.

## [0.0.8] - 2026-11-25

### Added

- The release workflow uploads the wheel and sdist to PyPI as
  `standards-sync`, by trusted publishing (OpenID Connect, no stored
  token), after the GitHub release is published.
- CI tests on Python 3.16, the next release, while it is a pre-release.
  The job warns without blocking a merge.

## [0.0.7] - 2026-11-25

### Added

- The README and the assurance case link the project's OpenSSF Best
  Practices passing badge, where every criterion's evidence is recorded.

### Fixed

- A `STANDARDS_TARGETS` entry that is blank only once `Path` normalises
  it, such as `./ /` (a directory named by one space), is now ignored
  like any other blank entry instead of becoming a target. Found by the
  Atheris fuzzer on pull request #12; the input joins the corpus and
  the Hypothesis examples.

## [0.0.6] - 2026-11-25

### Added

- `ROADMAP.md`: what the project plans, and does not plan, through 2027.
- `docs/ASSURANCE.md`: the security assurance case (requirements, threat
  model, trust boundaries, secure design, common weaknesses countered).
- `CONTRIBUTING.md` names the coding standards, requires tests for new
  functionality and a regression test for each fix, and sets out what a
  review checks.
- `GOVERNANCE.md` lists the roles and their responsibilities, and states
  the continuity gap: one maintainer, bus factor 1.

## [0.0.5] - 2026-11-25

### Added

- Every release carries its signature and provenance as assets, where the
  OpenSSF Scorecard's Signed-Releases check looks for them: the workflow
  attaches the build provenance bundle as
  `standards-sync-<version>.intoto.jsonl` and signs `SHA256SUMS` with
  Sigstore (`SHA256SUMS.sigstore.json`). Releases 0.0.1 to 0.0.4 gained
  `SHA256SUMS.sig`, signed with the maintainer's SSH key, and 0.0.3 and
  0.0.4 their original provenance bundles. `docs/VERIFYING.md` shows how
  to check each.

### Changed

- `KEYS.asc` allows its keys in the `file` namespace as well as `git`,
  so `ssh-keygen -Y verify` accepts the release checksum signatures.

## [0.0.4] - 2026-11-25

### Added

- Coverage-guided fuzzing with Atheris (`fuzz/fuzz_atheris.py`, seeded
  from `fuzz/corpus/`), run in CI's new `fuzz` job and by
  `make fuzz-atheris` on Linux x86-64. It checks the STANDARDS_TARGETS
  parser, `blob_of` and the drift check against a byte comparison. The
  OpenSSF Scorecard recognises Atheris, not Hypothesis, so its first run
  on `main` reported the project as not fuzzed.

### Changed

- The dev tools declare their own floor, Python 3.10
  (`[tool.uv.dependency-groups]`), so `uv.lock` no longer resolves them for
  3.9. Dependabot's `uv` update had failed there: griffe 2.3 needs 3.10.
  `standards-sync` keeps its 3.9 floor, checked by `tests/smoke.py`.
- Dependencies: `astral-sh/setup-uv` 10.3.3 to 10.4.0, `ossf/scorecard-action`
  to its latest release, and the dev container's Node feature 1.7.1 to
  2.1.2 (Dependabot #6 and #7); `uv lock --upgrade` for the dev tools.

## [0.0.3] - 2026-11-25

### Added

- `standards-sync` installs as a command: `uv tool install` from the
  repository, or `make install` (with `PREFIX` and `DESTDIR`), which also
  installs a manpage and bash, zsh and fish completions generated from the
  argument parser. `--help` now documents the environment variables and
  the exit status.
- One gate, `make check`: ruff lint and format, the complexity ceilings of
  `AGENTS.md` section 0 for every function (`scripts/check_complexity.py`,
  with an empty baseline that may only shrink), codespell, REUSE 3.3,
  markdownlint, actionlint, tests at 95 percent branch coverage or more
  (99 now), property-based fuzzing with a regression corpus, a strict
  manual build, an API breakage check against the last release,
  pip-audit, and a byte-for-byte reproducible build.
- `scripts/check_docs.py` holds this README to `README-TEMPLATE.md`'s
  heading order with no unresolved tokens, the GitHub PR template to
  `PR-TEMPLATE.md`, the version carriers to one version, every document
  to `gh`'s real `name` field, and every manual page to the author link.
- CI on Linux and macOS with Python 3.10 and 3.15 and a 3.9 smoke test, plus the README Quick
  Start run as written, a staged install, the dev container, a link
  check, dependency review, and a `validate` job that requires them all.
- A manual built with Zensical and deployed to GitHub Pages by Actions,
  with architecture, policies, migration, packaging and verification
  pages, five decision records, and an API reference generated from the
  docstrings by mkdocstrings; ruff's D1 rules require a docstring on
  every public function.
- A release workflow: blocking preflight (signed annotated tag, message,
  on `main`, versions), assets with SHA-256 sums, a CycloneDX SBOM and
  SLSA provenance, notes in the section order of `AGENTS.md` section 3,
  and an audit of the published release. `workflow_dispatch` runs it dry.
- `KEYS.asc` (the SSH signing keys), `DEVELOPMENT.md`, `GOVERNANCE.md`,
  `SUPPORT.md`, issue and PR templates, `CODEOWNERS`, Dependabot for
  Actions, uv and the dev container, the OpenSSF Scorecard,
  `.editorconfig`, a pre-commit config, a dev container, a VHS demo and a
  logo.

### Changed

- `AGENTS.md`, `GEMINI.md`, `PR-TEMPLATE.md` and `REPO-STANDARD.md` catch up
  with the workspace. They had been edited in `~/Code` and in the dotfiles
  copy since October (the zero-open rule, GitHub Pages by Actions, the latest
  ssg, the release-title field), so this repository, the canonical source,
  was the oldest copy. `AGENTS.md` section 8 also names the audit tool's
  real path, `Public/Python/code-portfolio-compliance`.
- The README follows `README-TEMPLATE.md`.
- `CONTRIBUTING.md` sends work to the `feat/v<next-version>` branch, as
  `AGENTS.md` section 3 requires, instead of a branch from `main`.
- `SECURITY.md` states response times, the supported version and the scope.
- The `sync.py` functions over the complexity ceilings (`check_sync`,
  `find_canonical_source`, `get_target_dirs`, `check_target_file`) are
  split into private helpers, with no change in behaviour. The usage line
  names the installed command, `standards-sync`.

### Fixed

- `REPO-STANDARD.md` told agents to run `gh release view --json` with a
  `title` field, which `gh` does not have; it is `name`, as `AGENTS.md`
  already said.
- `sync.py` passes ruff: three blind `except Exception` and a silent
  `try`/`except`/`pass` now catch the errors they mean.
- `sync.py --push` no longer overwrites a file edited in place. The post-merge
  hook pushed this repository's October files over newer copies in `~/Code`
  and both dotfiles copies. A target is now overwritten only when it matches
  the source or holds a version this repository once committed; any other is
  kept and reported, and `--push --force` overwrites it on purpose.
- `sync.py --push` and `--pull` leave a target that links to the source
  alone and report it `[LINKED]`. Copying a file onto itself failed with
  `[ERROR] ... are the same file` for every file, so `~/Code` could not
  link its standards to this repository. The per-file step of `--push`
  moves to `push_file`, which brings `push_sync` under the complexity
  ceilings (cyclomatic 10 to 6, cognitive 17 to 7).
- The dev tools can no longer resolve a `filelock` affected by
  GHSA-v4x8-3wr5-3wq8 and the other advisories fixed in 4.2.1: a uv
  constraint requires `filelock>=4.2.1` in every environment, and
  `pip-audit`, which pulls it in, installs only on Python 3.11 or later,
  as no fixed release supports older versions. pip-audit now queries OSV.
- Likewise `pytest>=9.0.3` (GHSA-6w46-j5rx-g56g). The fixed pytest needs
  Python 3.10, so the suite runs on 3.10 and 3.15, and the 3.9 floor is
  checked end to end by `tests/smoke.py`, which needs only the standard
  library. An OSV query over every version in `uv.lock` finds nothing else.
- Markdown lint findings across the standards: list spacing, a fenced
  block without a language, a table style, a code span with a trailing
  space.

## [0.0.2] - 2026-10-11

### Added

- Multi-target synchronization utility (`scripts/sync.py`) for workspace root
  and chezmoi dotfiles distribution.
- Git hooks installer for automated post-commit and post-merge synchronization.

### Changed

- Advanced version carriers for the 0.0.2 release iteration cycle.

## [0.0.1] - 2026-10-11

### Added

- Initial release of the global code standards and specifications repository.
- Master Code Repositories Standard (`AGENTS.md`).
- Global Standard and Conventions (`GEMINI.md`).
- Pull Request Specification (`PR-TEMPLATE.md`).
- Canonical README Standard (`README-TEMPLATE.md`).
- Repository Gold Standard (`REPO-STANDARD.md`).

[0.0.33]: https://github.com/sebastienrousseau/standards/compare/v0.0.32...v0.0.33
[0.0.32]: https://github.com/sebastienrousseau/standards/compare/v0.0.31...v0.0.32
[0.0.31]: https://github.com/sebastienrousseau/standards/compare/v0.0.30...v0.0.31
[0.0.30]: https://github.com/sebastienrousseau/standards/compare/v0.0.29...v0.0.30
[0.0.29]: https://github.com/sebastienrousseau/standards/compare/v0.0.28...v0.0.29
[0.0.28]: https://github.com/sebastienrousseau/standards/compare/v0.0.27...v0.0.28
[0.0.27]: https://github.com/sebastienrousseau/standards/compare/v0.0.26...v0.0.27
[0.0.26]: https://github.com/sebastienrousseau/standards/compare/v0.0.25...v0.0.26
[0.0.25]: https://github.com/sebastienrousseau/standards/compare/v0.0.24...v0.0.25
[0.0.24]: https://github.com/sebastienrousseau/standards/compare/v0.0.23...v0.0.24
[0.0.23]: https://github.com/sebastienrousseau/standards/compare/v0.0.22...v0.0.23
[0.0.22]: https://github.com/sebastienrousseau/standards/compare/v0.0.21...v0.0.22
[0.0.21]: https://github.com/sebastienrousseau/standards/compare/v0.0.20...v0.0.21
[0.0.20]: https://github.com/sebastienrousseau/standards/compare/v0.0.19...v0.0.20
[0.0.19]: https://github.com/sebastienrousseau/standards/compare/v0.0.18...v0.0.19
[0.0.18]: https://github.com/sebastienrousseau/standards/compare/v0.0.17...v0.0.18
[0.0.17]: https://github.com/sebastienrousseau/standards/compare/v0.0.16...v0.0.17
[0.0.16]: https://github.com/sebastienrousseau/standards/compare/v0.0.15...v0.0.16
[0.0.15]: https://github.com/sebastienrousseau/standards/compare/v0.0.14...v0.0.15
[0.0.14]: https://github.com/sebastienrousseau/standards/compare/v0.0.13...v0.0.14
[0.0.13]: https://github.com/sebastienrousseau/standards/compare/v0.0.12...v0.0.13
[0.0.12]: https://github.com/sebastienrousseau/standards/compare/v0.0.11...v0.0.12
[0.0.11]: https://github.com/sebastienrousseau/standards/compare/v0.0.10...v0.0.11
[0.0.10]: https://github.com/sebastienrousseau/standards/compare/v0.0.9...v0.0.10
[0.0.9]: https://github.com/sebastienrousseau/standards/compare/v0.0.8...v0.0.9
[0.0.8]: https://github.com/sebastienrousseau/standards/compare/v0.0.7...v0.0.8
[0.0.7]: https://github.com/sebastienrousseau/standards/compare/v0.0.6...v0.0.7
[0.0.6]: https://github.com/sebastienrousseau/standards/compare/v0.0.5...v0.0.6
[0.0.5]: https://github.com/sebastienrousseau/standards/compare/v0.0.4...v0.0.5
[0.0.4]: https://github.com/sebastienrousseau/standards/compare/v0.0.3...v0.0.4
[0.0.3]: https://github.com/sebastienrousseau/standards/compare/v0.0.2...v0.0.3
[0.0.2]: https://github.com/sebastienrousseau/standards/compare/v0.0.1...v0.0.2
[0.0.1]: https://github.com/sebastienrousseau/standards/releases/tag/v0.0.1
