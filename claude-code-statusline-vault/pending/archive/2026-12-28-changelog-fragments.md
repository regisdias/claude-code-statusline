---
type: pending
status: resolved
date: 2026-12-28
code: CCS-6
---

# Changelog by fragments

The maintainer decided on 2026-12-28, for all of their projects, that changelog entries go in per-change
fragments gathered at the release cut, to end the `CHANGELOG.md` conflict on every merge into `develop`.

## Resolution

Resolved on 2026-12-28 on `ci/52-changelog-fragments`
([#52](https://github.com/regisdias/claude-code-statusline/issues/52)), merged into `develop`:
`scripts/changelog.py` (`new`, `list`, `check`, `release`), its tests, `changelog.d/`, the CI job, the
versioned pre-push hook, and CONTRIBUTING, CLAUDE.md and the pull request template updated. Nothing was
under `[Unreleased]` to migrate. Reasoning in [[../../decisions/changelog-fragments]].

Nothing goes to `stg` or `main` until the maintainer asks; the next release is the first cut with
`python3 scripts/changelog.py release`.

Landed in `develop` on 2026-12-28 (merge `3bf6f5c`, together with #53), joined without a test run: a rule-only change, by the maintainer's call. Not yet in a release: next stop is `stg` when the maintainer asks.
