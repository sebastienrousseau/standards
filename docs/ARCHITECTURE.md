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

`STANDARD_FILES`: `AGENTS.md`, `DIAGRAM-STANDARD.md`, `GEMINI.md`, `IMPLEMENTATION-PLAN-TEMPLATE.md`,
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
it). Where mise installed the dotfiles, only `~/Code` is a target: the
machine applies that release, and a clone beside it is not in use. The
source itself, and a second path to a directory already listed,
are dropped by comparing resolved paths.

## The released text

The targets hold released copies, never links
([ADR 0007](adr/0007-released-copies-not-links.md)). When the source is a
git clone with a `v*` tag, check and push read the nine files from the
newest such tag (`git tag --list 'v*' --sort=-v:refname`), written by
`git show <tag>:./<file>` into a temporary directory that is removed when
the command ends. `--ref REF` reads another tag or commit, and an unknown
one is an error; `--ref WORKTREE` reads the working tree, for a
maintainer trying unreleased text. A source without git, or without a
tag, is read from its working tree. Unless `-q` is given, the command
first names the source and the revision it reads.

## The three operations

**Check** (`--check`) compares SHA-256 digests. Each file is `[OK]`,
`[MISSING]` or `[DRIFTED]`, with the first lines of a unified diff for a
drifted one. A target file that is a symbolic link is
`[LINKED] <file> -> <link target> (not a released copy)` and counts as
drift whatever it holds: a link into the source shows its working tree,
not a release. Check also reads each agent's user-level entry file
(AGENTS.md section 10.2) and reports, as drift, one that exists but does
not lead to the standards: `[UNLINKED] ~/.claude/CLAUDE.md does not point
to AGENTS.md`. `~/.claude/CLAUDE.md` must import an `AGENTS.md` with `@`
or name `~/Code/AGENTS.md`; `~/.codex/AGENTS.md` must name
`~/Code/AGENTS.md` or be the standard itself (start with its title
line); `~/.gemini/GEMINI.md` must name `~/Code/AGENTS.md`. A missing file
is not drift, since that agent may not be installed. standards-sync never
writes these files: the dotfiles own them. Check changes nothing and
exits 1 on any drift. With `-q` it prints one warning line, or nothing.

**Push** (`--push`, the default) copies each file to each target, with two
exceptions:

- A target file that is a symbolic link is replaced, the link itself and
  not the file it points to, by a regular file holding the released text,
  and reported as `[COPIED] <file>: replaced the link to <target> with a
  copy`. Nothing is lost: the file the link pointed to is untouched.
- A target file whose content is neither the released text nor any
  version this repository has committed was edited in place. It is
  `[KEPT]`, and the push exits 1
  ([ADR 0003](adr/0003-keep-edits-made-in-place.md)). `--pull` adopts the
  edit; `--push --force` overwrites it.

"Any version this repository has committed" is the set of git blob ids in
`git log --raw` for that file. `blob_of` computes a file's blob id the way
`git hash-object` does, and the fuzz suite checks the two agree.

**Pull** (`--pull`) copies the nine files from `~/Code` into the source's
working tree, then pushes the released text to every target except
`~/Code`. A file in `~/Code` that holds
an earlier version this repository committed was left behind, not edited:
it is `[STALE]` and not pulled, since pulling it would roll the source and
every mirror back, and the pull exits 1. `--pull --force` adopts it.

Every write, push or pull, goes to a temporary file beside the real one
and replaces it in one rename (`atomic_copy`), so an interrupted run never
leaves a half-written standard. A read-only file is refused, as an
in-place write would be.

## Git hooks

`--install-hooks` writes `post-commit` and `post-merge` hooks into the
source checkout that run `standards-sync --push` for `~/Code` alone, so
that a pull here leaves no changed files in a clone of the dotfiles. Since the push reads
the newest release, a commit or a merge reaches the copies with the first
push after it is tagged, not before.

## Why ~/Code holds copies, not links

The dotfiles used to make each file in `~/Code` a symbolic link into this
clone. Agents then read whatever branch the clone had checked out, and a
check compared each link with itself. `~/Code` now holds released copies
([ADR 0007](adr/0007-released-copies-not-links.md)): check reports a link
as `[LINKED]` drift, and push replaces it with the released file.
