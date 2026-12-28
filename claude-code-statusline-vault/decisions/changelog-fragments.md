---
type: decision
date: 2026-12-28
---

# Changelog entries are fragments, gathered at the release cut

## Decision

A change's `CHANGELOG.md` entry is written in a file of its own under `changelog.d/`, never directly
under `## [Unreleased]`. When the version is cut, `python3 scripts/changelog.py release <x.y.z>` builds
the version's section from the fragments, grouped by Keep a Changelog type, bumps `CCSL_VERSION` in both
implementations and deletes the fragments — the whole `chore(release): stamp vX.Y.Z` commit in one
command.

`python3 scripts/changelog.py check` refuses an entry written directly under `[Unreleased]` and a
malformed fragment. It runs in CI (job `changelog`, which is what guards pull requests from forks) and
in the versioned `.githooks/pre-push`, enabled per clone with `git config core.hooksPath .githooks`.

Decided by the maintainer on 2026-12-28 for all of their projects; implemented here in
[#52](https://github.com/regisdias/claude-code-statusline/issues/52).

## Why

Every task branch added its line at the same spot — right under `## [Unreleased]` — so any two branches
heading for `develop` conflicted on `CHANGELOG.md`, however unrelated the code. A file per change cannot
conflict with another file. The maintainer's other project that already worked this way stopped having
the conflict.

## What was adapted, and what was not

The model came from another of the maintainer's projects, which does the same with a Node script.
Taken: the fragment format (a `type:` header and a bullet body), the name derived from the branch, the
`new` / `list` / `check` / cut commands, and refusing to write anything if the cut fails halfway.

Left out: a second kind of fragment for a local test script, a deploy gate (nothing is deployed here),
and Node itself — this repository has no `package.json`, and `python3` is already what the README image
generators use. The types are Keep a Changelog's English ones, because this changelog is public.

Folded in instead: stamping `CCSL_VERSION`, which here must agree with the changelog
([[ci-on-push-and-pull-request]]). The `.ps1` keeps its BOM and CRLF through the stamp, and a test says
so ([[../bugs-fixes/2026-09-12-powershell-bom-and-variable-collision]]).

## Consequences

- At migration time `[Unreleased]` said "Nothing yet.", so no entry had to move to a fragment.
- A cut with no fragment is refused: if a change shipped without one, its entry is lost until someone
  rebuilds it from `git log`.
- Older version sections may still be edited by hand to fix a typo; only `[Unreleased]` is guarded.

See also [[branching-model]].
