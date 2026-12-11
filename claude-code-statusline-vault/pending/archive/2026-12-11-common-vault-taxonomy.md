---
type: pending
status: resolved
date: 2026-12-11
code: CCS-5
---

# Align the vault with the common vault taxonomy

The maintainer approved a common taxonomy for every vault on 2026-12-11: each note falls into one of
eight categories by what it **is** — overview, open items, decisions, business and rules, technical,
guides, plans and meetings, done and archived. The categories drive the legend and the regions of the
maintainer's cross-project vault graph. The task was to declare a type on every note, move notes whose
folder does not say their category, and update the Home, without breaking a single link.

## Resolution

Resolved on 2026-12-11, directly on `develop` (vault-only change). **No note needed to move and no
frontmatter needed to change:**

- Every note already declares `type:`, and the classifier reads `type` as well as `tipo`, with the
  English values this repository uses (`home`, `decision`, `architecture`, `guide`, `pending`,
  `bug-fix`).
- Every folder already names its category in English (`decisions/`, `architecture/`, `guides/`,
  `pending/archive/`, `bugs-fixes/`), and the classifier matches each of them. The recommended folder
  names of the taxonomy are Portuguese; renaming here would undo
  [[decisions/english-and-the-community-files]], and the taxonomy itself says an existing vault does not
  need to move folders when the type is declared.
- The Home's *Vault structure* section now maps each folder to its taxonomy category, and drops two
  stale claims left over from before the English rename (folder names "in Portuguese", and `arquivo/`
  instead of `archive/`).

## Before and after

Counted with the classifier itself, over every note in the vault.

| Category | Before | After |
|---|---|---|
| Overview | 1 | 1 |
| Open items | 0 | 0 |
| Decisions | 11 | 11 |
| Business and rules | 0 | 0 |
| Technical | 1 | 1 |
| Guides | 3 | 3 |
| Plans and meetings | 0 | 0 |
| Done and archived | 6 | 7 (this card) |
| Uncategorised | 0 | 0 |
| **Notes** | **22** | **23** |

Links checked before and after: every `[[...]]` and every relative markdown link to a `.md` resolves —
64 before and 68 after (the new links to this card), 0 broken.
