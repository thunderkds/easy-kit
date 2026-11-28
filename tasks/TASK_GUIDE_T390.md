# TASK_GUIDE — T390: A failed Companion score row stops the task
**Date**: 2026-11-29
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: Supervisor (T341)
**Agent guide**: `agents/common-infrastructure.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row: "A failed Companion score row does not stop a task: auto close-out checks only the `UI:` rows and
the merge gate reads companion rows only before Done, so the row moves to Done and the merge is allowed; also
let the Stage 4 doctrine say never to merge while it reads fail."

**Restated intent**:
> A task whose **Companion score** row reads a ticked `fail` does not move to Done on its own, so the merge gate
> keeps blocking it, and the doctrine says never to merge such a task.

**Out of scope**:
- Making the companion tools required: a blank, absent or `N/A` row still stops nothing.
- The three `UI:` rows' close-out rule (already enforced).
- The score floor and the `score` skill.

**Requirement Refs**: `docs/prd/PRD_companion-scoring.md` FR-015 (a tool that ran is binding), FR-006 and FR-014
(no row, no stop).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request — auto (Supervisor)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (**Companion score**)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in the PRD and are covered

---

## Dependencies & Reachability

**Depends on**: T193 — the Stage 4 doctrine paragraph "Binding only when used (4a, 4b)"

**Entry point**: `evidence_gaps` in `.claude/hooks/lib/auto_closeout.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | With the Companion score row ticked `fail` (also `failed`, bold) and every other check green, the close-out leaves the row in Ready for Review, writes `Paused: done not moved — …` naming that row, and adds the suffix to the hook-written result | "the row moves to Done" |
| 2 | After AC 1 the merge gate still blocks the task, naming the `Companion score` row | "the merge is allowed" |
| 3 | With the row absent, blank, `☐ N/A`, `☑ N/A` or `☑ pass`, the close-out moves the row as before | FR-006, FR-014 |
| 4 | `docs/claude-md/pipeline-stages.md` says never to merge while the row reads `fail`, and no longer says close-out skips the row | "let the Stage 4 doctrine say never to merge" |
| 5 | `docs/claude-md/tracks.md` `### Auto close-out` names the Companion score check | the same behaviour, in the track doctrine |
| 6 | A `git merge <task branch>` or a push of that branch is blocked when a bound row reads a ticked `fail` at the branch tip, with the task's row in Done, Todo or on no row at all | "the merge is allowed" (Debate: any lane) |
| 7 | AC 6's check allows: row absent, blank, `N/A` or `pass`; a command that brings in no task branch; any error while reading. A ticked `pass` at the tip wins over a stale `fail` in another checkout | FR-006, FR-014 |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

**Locked oracle**: none.

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | a constructed task in Ready for Review with a passing run record and a Companion score `☑ fail` | `close_out` returns False; the row stays | automated test |
| 2 | the same with `☑ pass`, blank, `N/A` or no row | `close_out` returns True | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest .claude/hooks/tests/test_t390_failed_score_closeout.py .claude/hooks/tests/test_t390_failed_score_gate.py tests/test_companion_doctrine.py tests/test_auto_verify.py .claude/hooks/tests/test_merge_gate_companion_rows.py -q
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T390.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T390.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/lib/auto_closeout.py` `evidence_gaps` — the `Gate 6: the … row is ☑ fail` branch.

**Vital slice**: the close-out refuses the move; the gate refuses to bring in a branch with a failed row.
**Cut list** (not covered, stated as limits): `gh pr merge`, `git pull`, `git rebase`, a merge by commit hash or
by a branch that names no single task, a later push of `main` alone, a command the resolver cannot read, and your
own terminal. The PRD text is not edited.

---

## Edge Case Checklist

- [ ] A failed row in the main checkout's copy and in a worktree copy resolves the same way the merge gate resolves it
- [ ] Prose "fail" in the Notes cell never counts (only the Result cell, ticked)
- [ ] Minimal track has no Evidence table: unchanged
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for "Auto close-out checks" and "checks the `UI:` rows"

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/lib/auto_closeout.py` | a ticked `fail` in the Companion score row is a gap |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | new fail-open `companion_blockers`, called beside `review_blockers` |
| `.claude/hooks/tests/merge_gate_guard.py` | add T390 to `AUTHORISED_TASKS` (T379 precedent: sign-off after a Debate) |
| `.claude/hooks/tests/test_t390_failed_score_gate.py` | new tests |
| `docs/claude-md/pipeline-stages.md` | "never merge" sentence |
| `docs/claude-md/tracks.md` | `### Auto close-out` check 2 |
| `.claude/hooks/tests/test_t390_failed_score_closeout.py` | new tests |
| Pre-existing pin tests | `tests/test_companion_doctrine.py:100` pins the old close-out sentence: repoint |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | not needed |
| `skills/score/SKILL.md` | the row's writer is unchanged |

---

## Test Plan

Red first: the new test file against the unchanged module. Then the four files of the verification command.

---

## Questions Log
- 2026-11-29 DEBATE where to enforce a failed Companion score row → C: close-out and a lane-independent gate check on merged or pushed task branches (Advocate 1: C; Advocate 2: C; Advocate 3: C) ⚠ decided for you — please review

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Risk High)
- [ ] Tests written AND pass — output pasted into the Evidence table
- [ ] verify (auto verify run)
- [ ] memory updated if new patterns
