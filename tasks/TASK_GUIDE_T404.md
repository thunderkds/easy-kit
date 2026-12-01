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

---

## Requirement (Pillar 1 — Adapt the requirement)

**Restated intent** (owner, 2026-11-30: "they overlap, so keep ONE task for them"): one branch, `fix/t404-guard-fixes`, carries the guard fixes of T402, T403, T390, T382, T237 and T162, each to its own guide's Acceptance Criteria. T381 was taken out on 2026-11-30 (owner: back in Todo as its own ticket). Every edit under `.claude/hooks/` was approved by the owner per ticket in session aeb96c93; `.claude/hooks/tests/merge_gate_guard.py` is the owner's file.

**Requirement Refs**: board rows T402, T403, T390, T382, T237, T162; `tasks/TASK_REVIEW_T404.md` § Auto decisions.

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | T402: every row of `tasks/TASK_GUIDE_T402.md` § Acceptance Criteria holds | T402 board row |
| 2 | T403: every row of `tasks/TASK_GUIDE_T403.md` § Acceptance Criteria (rule A) holds | T403 board row |
| 3 | T390: rows 1-5 of `tasks/TASK_GUIDE_T390.md` § Acceptance Criteria hold (6-7 are T400's) | T390 board row |
| 4 | T382: every row of `tasks/TASK_GUIDE_T382.md` § Acceptance Criteria holds, and the four commands of its failed verify run (`tasks/TASK_REVIEW_T404.md` decision 14) ask | T382 board row |
| 5 | T237: a crash in the merge gate or the spawn gate blocks, in the sensitive-path gate asks; `write_slot` swaps the report in whole; `MANIFEST` ships `scripts/token_meter.py` | T237 board row |
| 6 | T162: every row of `tasks/TASK_GUIDE_T162.md` § Acceptance Criteria holds, and review P2-1 (git decides whether the board file is ignored) | T162 board row |
| 7 | `.claude/hooks/tests/test_merge_gate_guard.py` expects T346, T348, T380, T379, T205, T325, T401 and T404 (from T405) | owner, 2026-11-30 |
| 8 | No test that passes on `main` fails on the branch, except pins that compare the gate with the fork point and the allowlist record line until `main` (`9eeaea1b`) is merged in | regression |

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_t402_atomic_verify_write.py .claude/hooks/tests/test_t403_test_only_verify.py .claude/hooks/tests/test_auto_verify_skip_pass.py tests/test_auto_verify_shell_suites_t368.py .claude/hooks/tests/test_t390_failed_score_closeout.py tests/test_companion_doctrine.py .claude/hooks/tests/test_t382_silent_writes.py .claude/hooks/tests/test_t382_fix_round.py .claude/hooks/tests/test_t237_atomic_report.py .claude/hooks/tests/test_t237_gate_crash.py tests/test_t237_token_meter_ships.py tests/test_stage_names.py tests/test_board_untrack_kanban.py .claude/hooks/tests/test_merge_gate_guard.py -q -p no:cacheprovider
```

**T390 at its real surface** (added 2026-12-01 after auto verify run `69fb3cc9` could not build the close-out setup within its budget): `python3 -B tasks/T404_drive_t390.py` builds a throwaway kit project per case with the hooks of `main` and of this checkout, runs the real Stop hook with a stub `claude` answering PASS and the real detached close-out, and prints where the task row ends up. It takes about 2 seconds. Expected: `main` case=fail -> Done (the defect); HEAD case=fail -> Ready for Review with `Paused: done not moved — the \`Companion score\` row is \`☑ fail\``; case=none -> Done on both.
