---
type: Changed
---
- **Changelog entries are now fragments in `changelog.d/`**
  ([#52](https://github.com/regisdias/claude-code-statusline/issues/52)). Contributors no longer edit
  `## [Unreleased]`: two branches adding their line there conflicted on every merge. `python3
  scripts/changelog.py new` creates the branch's fragment, and `release <x.y.z>` cuts the version —
  changelog section and `CCSL_VERSION` in both scripts in one command. CI and an opt-in pre-push hook
  (`git config core.hooksPath .githooks`) reject an entry written directly under Unreleased. Nothing
  changes in the bar itself.
