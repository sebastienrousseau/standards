<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# 0007: ~/Code holds released copies, not links

**Status**: Accepted, 2026-12-16 (owner decision D1, shipped in 0.0.23).
Supersedes the linking described in
[0002](0002-one-canonical-source.md) and changes how a push treats a link.

## Context

Two findings, from the 0.0.23 review of `standards-sync`:

- **F1.** `~/Code` held symbolic links into this repository's working
  tree, so every agent on the machine read whatever branch the clone had
  checked out: an unmerged edit on a topic branch became the rule
  everywhere the moment it was saved.
- **F2.** `--check` compared a linked file with itself and reported
  `[OK]`, so the drift F1 caused could never be seen.

## Decision

The owner's decision, D1 of 2026-12-16: "~/Code holds released copies,
not symlinks". Therefore:

- The canonical text is the latest release. When the source is a git
  clone with a `v*` tag, `standards-sync` reads the standard files from
  the newest such tag (`git show <tag>:<file>`, into a temporary
  directory) for both `--check` and `--push`. `--ref REF` names another
  revision; `--ref WORKTREE` reads the working tree. A source without git
  or without a tag is read as before, from its working tree.
- `--check` reports a target file that is a symbolic link as
  `[LINKED] <file> -> <link target> (not a released copy)` and counts it
  as drift, whatever its content.
- `--push` replaces such a link, the link itself and not the file it
  points to, with a regular file holding the released text, in one
  rename, and says so.
- [ADR 0003](0003-keep-edits-made-in-place.md) is unchanged: whether a
  target's content is a published version is still decided from the
  repository's whole history, so an edit made in place is still kept.

## Consequences

The `post-commit` and `post-merge` hooks push released text only: a
commit or a merge here no longer reaches `~/Code` until it is tagged.
Maintainers who want to try unreleased text on their own machine run
`standards-sync --push --ref WORKTREE`, and a later plain push brings the
copies back to the release. A `--check` that passed on a linked `~/Code`
now fails until a push replaces the links; the dotfiles' link step has to
copy instead of link, or each `chezmoi apply` brings the links back.
