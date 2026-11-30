# TASK_GUIDE — T359: A PM-style role beside `packs/tech-lead`
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P3
**Assigned agent**: common-infrastructure

---

The request (board row, registered 2026-11-25, GitHub #122): a PM-style role beside
`packs/tech-lead` (T218/T219 shipped the tech-lead part): scope, roadmap and top-document upkeep.
Follow the shape of `packs/tech-lead`. Write the full guide sections (Acceptance Criteria, tests)
at Stage 2 of this task.

## Owner decision (by the brain, 2026-11-30)

The owner is away and told the brain to choose ("you choose the options in case I don't avail
now"). The board asked what the PM role owns. The choice, the smallest one, from the ticket's own
words:

- **Owns**: the project's scope (`PROJECT_SPEC.md` scope and out-of-scope lines), the roadmap (one
  roadmap file, proposed by the role and kept current), and upkeep of the top documents
  (`README.md`, `PROJECT_SPEC.md`): it flags or proposes edits when they drift from what shipped.
- **Does not own**: code, tests, board card moves, merges or priorities; the Supervisor keeps the
  board and the user decides priorities.
- It ships as a pack (`packs/pm` or the name Stage 2 picks), opt-in like `packs/tech-lead`.
- After it ships, comment on GitHub #122 that the tech-lead part shipped; if `gh` is not logged in,
  say so in the report instead.

**Depends on**: None
