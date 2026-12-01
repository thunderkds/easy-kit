# TASK_GUIDE — T400: The merge gate reads a failed Companion score row in any column
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P2
**Assigned agent**: common-infrastructure (the owner writes the code: `.claude/hooks/` changes are the owner's, user 2026-11-30 [ticket])
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/common-infrastructure.md`
6. Read `memory/codebase-map.md` (C2)
7. Read `tasks/TASK_GUIDE_T390.md` (AC 6-7, cut list) and `tasks/TASK_REVIEW_T390.md` rounds 4-5, on branch `fix/t390-failed-score-blocks` until T390 merges

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-29 [admin]: T390 AC 6-7, dropped by the user's answer A): "The merge gate does not read a failed Companion score row once the task leaves Ready for Review; check the merged or pushed task branch in any column." From T390 review round 5: "the gate reads only the first score row of a copy, the close-out reads every row of the report's folder; the gate reads the main checkout first, so a worktree fail under an unticked main row is held by the close-out and allowed by the gate; a fail below the first row of the gate's copy, with the report in another folder, is read by neither."

**Restated intent**:
> A merge or push of a task branch whose review file holds a ticked failed Companion score row is blocked, whatever column the task's board row is in, and the gate reads every score row of both copies (main checkout and worktree).

**Out of scope**:
- The close-out half (T390, merged first).
- The `UI:` rows' split-copy gap (noted in T390, its own ticket if wanted).
- The PRD FR-004 text.

**Requirement Refs**: FR-004 of `docs/prd/PRD_companion-scoring.md` (a failed score blocks the task).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [ ] Restated intent confirmed (Supervisor) — after T390 merges
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (Companion score row, merge gate)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [ ] Requirement Refs checked against the PRD

---

## Dependencies & Reachability

**Depends on**: T404
> Was T390, folded into T404 on 2026-11-30: the close-out half and its tests; the same gate readers.
**Entry point**: `failed_companion_rows`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | A merge of a task branch whose review file has a ticked fail score row is blocked with the task in Todo, In Progress, Ready for Review or Done | "in any column" |
| 2 | A push of that branch is blocked the same way, for each push form `tasks/TASK_REVIEW_T390.md` round 4 lists | "merged or pushed task branch" |
| 3 | A fail in the second or a later score row blocks | "reads only the first score row" |
| 4 | A fail in the worktree copy under an unticked main-checkout row blocks | "main checkout first" |
| 5 | One `pass` row, `N/A`, a blank row and an unticked template row do not block | negative |
| 6 | The gate allowlist and gate-unchanged pin tests are updated by name, with the user's sign-off recorded (they pin the gate file) | the gate is a protected file |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | a constructed project per AC 1-4 row; the real gate hook run on `git merge <branch>` / `git push` | exit 2 with the failed row named | automated test |
| 2 | AC 5 rows | exit 0 | automated test |

### Verification Command (exact, runnable)

```bash
python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_t400_gate_score_any_column.py .claude/hooks/tests/test_t390_failed_score_closeout.py -q -p no:cacheprovider
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T400.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T400.md`.

---

## Approach

**Pattern reference**: the T390 close-out read (`evidence_gaps` in `.claude/hooks/lib/auto_closeout.py`, every score row of the report's folder, union with the gate's own read) — make the gate read the same rows.

**Vital slice**: AC 1, 3, 4 — the gate reads every row of both copies, in any column.
**Cut list**: push forms beyond round 4's list.

---

## Edge Case Checklist

- [ ] A task with no review file is not blocked by this check
- [ ] A merge of `main` into a branch (T401) is not read as a task merge
- [ ] Pin-test pre-flight: the gate-unchanged tests (`test_merge_gate_is_untouched`, `test_ac4_merge_gate_file_is_unchanged`, `test_ac7_every_gate_commit_since_the_base_names_an_authori…`)
- [ ] Stale references: T390's cut-list line "the merge gate reads the row only in Ready for Review"; `docs/claude-md/pipeline-stages.md` Stage 4 text

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | read score rows in any column, every row, both copies |
| `.claude/hooks/tests/test_t400_gate_score_any_column.py` | new tests |
| Pre-existing pin tests | the three gate-unchanged tests above |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json` | the owner's |

---

## Test Plan

Constructed projects with a board, a task branch and review files in both copies; the real gate hook run on merge and push commands.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (High risk)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T400.md` (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run
- [ ] Supervisor notified: task ready for Stage 4 review
