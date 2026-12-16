<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Architecture

`standards-sync` is the Python package `standards_sync`
(`src/standards_sync`), with no dependencies beyond the standard library
and `git`. Its modules follow the work it does: `discovery` finds the
source and the targets, `check` compares them, `transfer` pushes and
pulls, `hooks` installs the git hooks and `cli` reads the command line.
The package re-exports every public name, so `import standards_sync`
gives the whole API.

The wheel installs the command as an entry point. Everywhere else,
`make install`, the release's `standards-sync` asset and the distribution
packages, it is one executable file: a zipapp of the package that
`scripts/build_zipapp.py` builds with sorted, uncompressed entries and
fixed timestamps, so two builds of one commit are byte-identical
([ADR 0006](adr/0006-a-package-when-sync-grows.md)).

## The files it manages

`STANDARD_FILES`: `AGENTS.md`, `GEMINI.md`, `IMPLEMENTATION-PLAN-TEMPLATE.md`,
`MCP-SERVER-STANDARD.md`, `PR-TEMPLATE.md`, `README-TEMPLATE.md`,
`REPO-STANDARD.md` and `WEBSITE-STANDARD.md`. Nothing else is read or
written, apart from the git hooks that `--install-hooks` installs.

## Finding the source

When `$STANDARDS_REPO` is set, it is the source, and the only one: if it
does not hold `AGENTS.md`, every command exits 1 and says so, rather than
using another source the user did not name. Otherwise
`find_canonical_source` returns the first directory holding a readable
`AGENTS.md`, trying in order:

1. The directories above the running script, each first as
   `<dir>/defaults/Code` (a dotfiles checkout) and then as `<dir>` (this
   repository).
2. The clone `~/Code/AGENTS.md` links to, then
   `~/Code/Public/Python/standards`, `~/Code`, `~/.dotfiles/defaults/Code`
   and `~/.local/share/chezmoi/defaults/Code`.

## Finding the targets

`get_target_dirs` uses `$STANDARDS_TARGETS` when it is set (directories
separated by `:`). Otherwise the targets are `~/Code`,
`~/.dotfiles/defaults/Code`, `~/Code/Public/Shell/dotfiles/defaults/Code`
and `~/.local/share/chezmoi/defaults/Code`, keeping only those that exist
(`~/Code` is kept whenever the home directory exists, so a push can create
it). The source itself, and a second path to a directory already listed,
are dropped by comparing resolved paths.

## The three operations

**Check** (`--check`) compares SHA-256 digests. Each file is `[OK]`,
`[MISSING]` or `[DRIFTED]`, with the first lines of a unified diff for a
drifted one. It changes nothing and exits 1 on any drift. With `-q` it
prints one warning line, or nothing.

**Push** (`--push`, the default) copies each file to each target, with two
exceptions:

- A target that is a link to the source file is `[LINKED]` and left alone:
  it is always in sync, and copying a file onto itself fails.
- A target file whose content is neither the source's nor any version
  this repository has committed was edited in place. It is `[KEPT]`, and
  the push exits 1 ([ADR 0003](adr/0003-keep-edits-made-in-place.md)).
  `--pull` adopts the edit; `--push --force` overwrites it.

"Any version this repository has committed" is the set of git blob ids in
`git log --raw` for that file. `blob_of` computes a file's blob id the way
`git hash-object` does, and the fuzz suite checks the two agree.

**Pull** (`--pull`) copies the eight files from `~/Code` into the source,
then pushes to every target except `~/Code`. A file in `~/Code` that holds
an earlier version this repository committed was left behind, not edited:
it is `[STALE]` and not pulled, since pulling it would roll the source and
every mirror back, and the pull exits 1. `--pull --force` adopts it.

Every write, push or pull, goes to a temporary file beside the real one
and replaces it in one rename (`atomic_copy`), so an interrupted run never
leaves a half-written standard. A link to another file is written through,
and a read-only file is refused, as an in-place write would be.

## Git hooks

`--install-hooks` writes `post-commit` and `post-merge` hooks into the
source checkout that run `standards-sync --push`, so a commit or a pull
here reaches the copies at once.

## How ~/Code links to this repository

The dotfiles (`install/migrate/link-standards.sh`) make each file in
`~/Code` a symbolic link into this clone when the clone exists. An edit in
`~/Code` is then an edit here, visible to `git status`, and push and pull
both leave the link alone.
