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

---

## Requirement (Pillar 1 — Adapt the requirement)

Add a third track, the **middle track**, as doctrine (docs + template), with no hook or settings change.

- Chosen only by the user: the reply `middle`, or a request that says the user will review the PR.
  The Supervisor never picks it alone and never offers it (the "never recommend a lower track" rule holds).
- Eligible only when the track rule puts the task on the extended track **only** for C2 and/or Risk
  Medium. C3, Risk High, a Gate-2 word or *migrate*, a user-data change, more than one session or agent,
  or a UI component keep the task on the extended track; the Supervisor says why in one line.
- Flow: a short guide from a new `templates/TASK_GUIDE_middle_template.md` (Requirement, Acceptance
  Criteria, Verification Command, Test Plan); no Stage 0–2; test first; change; the one `Reviewer: <ID>`
  spawn (code-review, security-review at Risk Medium) with its Evidence in `tasks/TASK_REVIEW_<ID>.md`;
  board row at Ready for Review marked `| Track: middle`; auto verify; the user's PR review; merge.
- No Debate, no `resolve-question` Scanners: a decision that would need either moves the task up to
  the extended track.

Hook fit (checked at Stage 2, read only): every hook treats a task with a guide as extended
(`lib/auto_mode.py`: "`| Track: minimal` means minimal, anything else extended";
`pre_bash_block_unsafe_merge.py` AC 6 scope). So the merge gate still requires the reviewer record and
the auto verify pass; the guide hook requires Requirement, Acceptance Criteria, Verification Command
(`guide_sections.REQUIRED_SECTIONS`). The short template carries exactly those. No hook change is needed.

## Acceptance Criteria

1. `docs/claude-md/tracks.md` has a `## Middle track` section: how the user picks it, the eligibility
   rows, the numbered flow, what it drops and keeps, the move-up rule, its Hard-Stop Gates table, and
   the announcement `Track: middle — <reasons>`.
2. `templates/TASK_GUIDE_middle_template.md` exists with the three sections the guide hook requires and a
   Test Plan; a guide made from it passes `guide_sections.missing_guide_sections` once filled.
3. `AGENTS.md` `## Tracks` names the middle track in one sentence with the pointer; the byte cap in
   `tests/test_claude_md_slim.py` moves only by the bytes added, with a recorded reason.
4. `PROJECT_SPEC.md` glossary has a `Middle track` row with a "Not ..." line.
5. A `| Track: middle` board row reads as extended to `lib/auto_mode.py` and as not-minimal to
   `stop_review_reminder.py` (so the reviewer and verify gates hold).
6. No file under `.claude/hooks/` or `.claude/settings*.json` changes.

## Verification Command

```
python3 -m pytest tests/test_t356_middle_track.py tests/test_tracks.py tests/test_claude_md_slim.py tests/test_agents_md_primary.py -q
python3 -m pytest tests -q   # known base failure: test_board_triage guide list (T359, T404)
git diff --name-only main... -- .claude/hooks .claude/settings.json .claude/settings.local.json   # must print nothing
```

## Test Plan

New `tests/test_t356_middle_track.py`, one test per AC 1–6, written first and seen to fail.

## Files to Change (Predicted)

`docs/claude-md/tracks.md`, `templates/TASK_GUIDE_middle_template.md` (new), `AGENTS.md`,
`tests/test_claude_md_slim.py`, `PROJECT_SPEC.md`, `tests/test_t356_middle_track.py` (new),
`tasks/TASK_REVIEW_T356.md` (new), `PROJECT_KANBAN.md`.

## Files Must NOT Touch

`.claude/hooks/**`, `.claude/settings*.json`.
