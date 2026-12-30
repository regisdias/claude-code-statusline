---
type: decision
date: 2026-12-30
---

# Stale documentation is worse than none

## Decision

When a subject changes — the bar's format, a rule, a feature, a flow — the note that described the old
behaviour is **rewritten or deleted in the same delivery**. It is never kept beside the new one.

- Every behaviour change updates the knowledge notes on that subject (`decisions/`, `architecture/`,
  `guides/`, the README pair, `CLAUDE.md`).
- Whoever delivers searches the vault for the subject and fixes any note that contradicts the new
  behaviour — not only the note they meant to touch.
- An archived card (`pending/archive/`, `plans/archive/`) is the history of what was done. It is never a
  source for the current state.

## Why

The vault is the AI's memory between sessions. An outdated note sitting next to the current one is read
as truth just as readily: the agent finds it, believes it, and builds on it. No note at all would at
least send it to the code. A missing note costs a search; a wrong one costs a wrong change.

## Knowledge versus tasks, and which language each takes

The maintainer's cross-project rule (2026-12-30) separates the two: **knowledge** (business rules,
glossary, technical notes, guides, decisions, guidance) is written in English, because it is the AI's
memory and serves every language — the AI answers each person in their own. **Tasks and cards** are
written in the team's language, because people read them directly. Transition: new knowledge notes are
born in English, existing ones move to English when they are touched; no mass translation and no file
renames, so `[[...]]` links do not break.

This repository already satisfies it and goes further: it is public, so the whole vault, cards included,
is in English ([[english-and-the-community-files]]). Here the team's language is English.
