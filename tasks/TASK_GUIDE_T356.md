# TASK_GUIDE — T356: A review-only middle track for medium changes
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P2
**Assigned agent**: common-infrastructure

---

The request (board row, registered 2026-11-25): a middle track for medium changes, "do it, I'll
review the PR": lighter than the extended track, more than the minimal one. Tracks are defined in
`docs/claude-md/tracks.md` and summarised in `AGENTS.md`. Write the full guide sections (Acceptance
Criteria, tests) at Stage 2 of this task.

## Owner decision (by the brain, 2026-11-30)

The owner is away and told the brain to choose ("you choose the options in case I don't avail
now"). The board asked what the middle track drops: the guide, the Reviewer spawn, or auto verify.
The choice, the smallest and most reversible one:

- **Drops**: the Stage 0-2 brainstorming, the Debate and `resolve-question` fan-outs; the guide is
  a short one (request, Acceptance Criteria, test plan), not the full template.
- **Keeps**: the guide file itself (the "No TASK_GUIDE = no work" gate), the one `Reviewer: <ID>`
  spawn and the auto verify run. The merge gate and the Stop hook check both, and this task must
  not change `.claude/hooks/` or `.claude/settings*.json`.
- The user's own PR review comes on top; the merge still waits for it unless the session tag says
  otherwise.

If the track cannot work without a hook or settings change, stop and say so in the report.

**Depends on**: None
