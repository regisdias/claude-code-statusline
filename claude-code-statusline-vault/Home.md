---
type: home
updated: 2026-12-28
---

# claude-code-statusline

A [Claude Code](https://claude.com/claude-code) status line showing the context window and your **real
plan usage** — the 5-hour block and the weekly limit — by reading `rate_limits` from the payload Claude
Code hands to the status line. The same numbers as `/usage`.

Public repository, MIT licence. Installing and using it are covered in the README
([English](../README.md) · [Portuguese](../README.pt-BR.md)); this is where the reasoning behind the
decisions lives, and what is still open.

## Where to start

| Topic | Note |
|---|---|
| How the script works inside | [[architecture/how-the-status-line-works]] |
| Why there are two implementations | [[decisions/two-implementations-shell-and-powershell]] |
| Why usage comes from the payload rather than estimated cost | [[decisions/plan-usage-comes-from-the-payload]] |
| Which language goes where | [[decisions/english-and-the-community-files]] |
| Why CI runs on push and pull request | [[decisions/ci-on-push-and-pull-request]] |
| Branching model: main → stg → develop → task | [[decisions/branching-model]] |
| Why the branch comes from `.git/HEAD` and not from `git` | [[decisions/branch-from-git-head]] |
| Why the update notice is opt-in and lives outside the bar | [[decisions/opt-in-update-notice]] |
| How the segment order is configured | [[decisions/configurable-segment-order]] |
| Why the bar wraps itself | [[decisions/wrap-to-terminal-width]] |
| Why the bar warns about pace, and when it stays quiet | [[decisions/pace-projection]] |
| Why the branch says `git` rather than a glyph | [[decisions/branch-label-as-text]] |
| Why changelog entries are fragments in `changelog.d/` | [[decisions/changelog-fragments]] |
| Why there is one validation command, and what it checks | [[decisions/one-validation-command]] |
| Why a changed subject rewrites or deletes its old note | [[decisions/stale-documentation-is-worse-than-none]] |
| Testing without opening Claude Code | [[guides/testing-locally]] |
| Regenerating the README images | [[guides/regenerating-readme-images]] |
| Validating on a Mac | [[guides/validating-on-macos]] |
| PowerShell traps that already cost us | [[bugs-fixes/2026-09-12-powershell-bom-and-variable-collision]] |
| Why a full bar came out crooked on macOS | [[bugs-fixes/2026-09-12-bsd-seq-widened-the-full-bar-on-macos]] |
| Why the cost read `$12,00` on a Mac set to Portuguese | [[bugs-fixes/2026-09-13-comma-locale-broke-the-numbers]] |
| Why `grep -q` in a pipe could fail a test at random | [[bugs-fixes/2026-12-28-grep-q-race-under-pipefail]] |
| Why 85% drew one block less on Windows | [[bugs-fixes/2026-12-28-half-block-rounded-to-even-on-powershell]] |

## Open items

None.

Resolved ones live in `pending/archive/` — the most recent is
[[pending/archive/2026-12-28-validation-command|one validation command]] (CCS-7), merged together with
[[pending/archive/2026-12-28-changelog-fragments|changelog entries as fragments]] (CCS-6); before
them, [[pending/archive/2026-12-11-common-vault-taxonomy|aligning the vault with the common taxonomy]]
(CCS-5), and [[pending/archive/2026-09-13-branch-glyph-on-macos|swapping `⎇` for `git`]]
(CCS-4), which closed alongside [[pending/archive/2026-09-12-confirm-on-macos|validating on macOS]]
(CCS-1).

## What is generated, not written by hand

| File | Comes from |
|---|---|
| `assets/demo.svg`, `assets/demo-fallback.svg` | `python3 scripts/generate-svg.py`, from the script's real output |
| `assets/social-preview.png` | `python3 scripts/generate-social-preview.py` — the GitHub share card |

Changed the bar's format? Regenerate and commit it in the same change — CI fails if they fall behind.

## Vault structure

Every note falls into one of the eight categories of the maintainer's common vault taxonomy, by what it
is, and declares a `type:` in its frontmatter. Folder names and file names are in English, like
everything a person reads here ([[decisions/english-and-the-community-files]]); the cross-project
tooling reads `type:` and these folder names (applied in
[[pending/archive/2026-12-11-common-vault-taxonomy|CCS-5]]).

| Folder | What goes in | Category | `type` |
|---|---|---|---|
| `Home.md` | This note | Overview | `home` |
| `pending/` | One note per open item | Open items | `pending` |
| `pending/archive/` | Resolved items | Done and archived | `pending` (`status: resolved`) |
| `decisions/` | The standing decision and the reason for it | Decisions | `decision` |
| `architecture/` | How the script works and where the data comes from | Technical | `architecture` |
| `guides/` | How-to: testing, publishing, debugging | Guides | `guide` |
| `bugs-fixes/` | Problem found, cause and fix | Done and archived | `bug-fix` |
| `plans/` | Execution plans; `archive/` for finished ones | Plans and meetings | `plan` |
| `roadmap/` | What is intended to be added | Plans and meetings | `roadmap` |
| `meetings/` | Minutes, if any | Plans and meetings | `meeting` |
| `_assets/` | Images used by the notes | — | — |
