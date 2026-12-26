<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# standards

This repository holds the rules every repository by Sebastien Rousseau
follows, and `standards-sync`, the command that keeps every copy of them
identical.

## The standards

| File | What it governs |
| :--- | :--- |
| [AGENTS.md](AGENTS.md) | How an agent or a person works in a repository: hygiene first, invariants, the definition of done, versioning, commits, compliance tiers. |
| [GEMINI.md](GEMINI.md) | The pointer file Gemini and other agents read first. |
| [Repository gold standard](REPO-STANDARD.md) | The eight-category scorecard and the phases that reach 10 in each. |
| [README template](README-TEMPLATE.md) | The layout of every primary README. |
| [PR template](PR-TEMPLATE.md) | The shape of every pull request description. |
| [Implementation plan template](IMPLEMENTATION-PLAN-TEMPLATE.md) | The title, sections, two scorecards, labels and tone of every `<repo> - Plan`; rendered by [the HTML template](https://github.com/sebastienrousseau/standards/blob/main/docs/templates/implementation-plan.html), indexed in [PLANS.md](PLANS.md). |
| [MCP server standard](MCP-SERVER-STANDARD.md) | Which repositories count as MCP servers, their glama.json and badge, the Glama listing, tool quality and the checks behind grade A. |
| [Website standard](WEBSITE-STANDARD.md) | Hosting, the Cloudflare zone, build, SEO, search consoles and checks for every website, with the per-site runbook. |
| [Diagram standard](DIAGRAM-STANDARD.md) | MermaidJS diagram types, golden-ratio balance, vector icon tiles, WCAG 2.2 AAA light/dark contrast, figure legends and acronym glossaries. |

## Where the copies live

The files in this repository are the canonical source. `~/Code` and the
dotfiles hold copies of the latest release, never links into a clone. A
rule is changed here, in a pull request, and once it is released
`standards-sync` carries it to the copies; see
[Architecture](ARCHITECTURE.md).

## standards-sync

```bash
standards-sync --check   # report drift from the latest release, change nothing
standards-sync --push    # copy the latest release's files to every target
standards-sync --pull    # adopt an edit made in ~/Code, then push the release on
standards-sync --check --ref WORKTREE  # compare with the working tree instead
```

[Policies and stability](POLICIES.md) lists what each release promises,
[Packaging](packaging.md) is for anyone packaging the command, and
[Verifying releases](VERIFYING.md) checks a tag or a download, and the
[security assurance case](ASSURANCE.md) explains why the security
requirements hold.
