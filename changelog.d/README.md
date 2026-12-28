# changelog.d — one changelog entry per change

Each branch writes its `CHANGELOG.md` entry **here**, in a file of its own, instead of under
`## [Unreleased]`: two branches editing the same lines of the changelog conflicted on every merge into
`develop` ([#52](https://github.com/regisdias/claude-code-statusline/issues/52)). When the version is
cut, `python3 scripts/changelog.py release <x.y.z>` moves every fragment into the version's section,
grouped by type, and deletes the files.

Create the current branch's fragment with `python3 scripts/changelog.py new [--type Fixed]`. The file
is named after the branch without its prefix (`52-changelog-fragments.md`):

```markdown
---
type: Fixed
---
- **What changed, for whoever uses the bar**
  ([#52](https://github.com/regisdias/claude-code-statusline/issues/52)). Why it changed.
```

`type` is one of `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`. CI and the
pre-push hook (`python3 scripts/changelog.py check`) reject a malformed fragment and any entry written
directly under `## [Unreleased]`.
