<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Migrating

## From links in ~/Code to released copies

From 0.0.23, `~/Code` holds copies of the latest release, not links into
the clone ([ADR 0007](adr/0007-released-copies-not-links.md)). A
`--check` on a linked `~/Code` reports each link as `[LINKED]` and exits
1; a push replaces each link with the released file:

```bash
standards-sync --check    # each link reported as [LINKED]
standards-sync --push     # replace the links with released copies
standards-sync --check    # every target [OK]
```

An unreleased edit made through a link lives in the clone's working tree,
which the push leaves alone; commit it there. To keep trying unreleased
text, push it with `standards-sync --push --ref WORKTREE`.

## From the vendored script to an installed command

Older dotfiles installed `scripts/sync.py` as `~/.local/bin/standards-sync`.
To install it from this repository instead, with its manpage and
completions:

```bash
make PREFIX="$HOME/.local" install
```

or as a Python tool:

```bash
uv tool install git+https://github.com/sebastienrousseau/standards
```

With both installed, the first `standards-sync` on `PATH` runs;
`command -v standards-sync` shows which one.

## The release title field

Earlier copies of `REPO-STANDARD.md` told agents to read the release
title from a `title` field of `gh release view --json`. `gh` has no such
field; the release title is `name`. Use `gh release view <tag> --json name,body`.
