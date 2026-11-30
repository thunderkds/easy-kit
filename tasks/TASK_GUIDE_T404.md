# TASK_GUIDE — T404: Guard (hook) fixes, one task
**Date**: 2026-11-30
**Complexity Level**: C3
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (`.claude/hooks/` changes are the owner's: the owner approves each hook edit)

---

The owner folded seven overlapping guard tickets into this one task (2026-11-30, "keep ONE task").
They are Closed on the board as folded into T404. Their findings, guides and branches are the
scope of this task; read each before you change anything:

- T403: `tasks/TASK_GUIDE_T403.md` (no branch)
- T402: `tasks/TASK_GUIDE_T402.md` (no branch)
- T390: `tasks/TASK_GUIDE_T390.md`, branch `fix/t390-failed-score-blocks`
- T382: `tasks/TASK_GUIDE_T382.md`, branch `fix/t382-silent-writes`
- T237: branch `fix/t237-gate-silent-pass` (review `tasks/TASK_REVIEW_T237.md` on that branch)
- T162: `tasks/TASK_GUIDE_T162.md`, branch `fix/t162-untrack-online-board`
- T381: branch `fix/t381-hook-gaps`

Work on one branch for T404, push it, and leave the merge to the owner. Every edit under
`.claude/hooks/` waits for the owner's approval.

**Depends on**: None
