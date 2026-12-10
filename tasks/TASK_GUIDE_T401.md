# TASK_GUIDE — T401: Bringing `main` into a task branch is not refused for a parked ticket's old `main` commits
**Date**: 2026-11-29
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P0
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt. Read `memory/MEMORY.md` in full only if your work reaches what the slice misses
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C2 process from the Complexity matrix in your role guide

---

## Requirement (Pillar 1 — Adapt the requirement)

User, 2026-11-29, session `592d5a22` (`[admin]`), after the Supervisor reported that the parked-ticket
gate (T380) refuses `git merge main` into every task branch while 9 tickets are parked:
> "if belong to the kit safety, let remove it"

Observed refusal (in `../wt-t389`, `git merge main`):
> "T162 is parked (...) and main brings in commits of its branch, or that cannot be ruled out; if the ticket is no longer parked, replace its line with `Resumed: …` (T380)"

Cause: `branch_carries_task_work` counts a merge base of `main` and a parked branch as the parked
ticket's work when that base is not in the task branch's `HEAD`, even when the base is a commit of
`main` itself. A task branch behind `main` is then refused for every parked ticket.

**Restated intent**:
> A merge or `git pull .` into a task branch is not refused by the parked-ticket gate for commits that are already on the default branch. A parked ticket's own commits still never ship.

**Scope decision (Supervisor, under the user's "do not ask me")**: narrow the false refusal, do not
delete T380. The user's words allow removal; the narrow change frees every stalled session and keeps
the check that a parked ticket's own work never reaches `main`.

**Out of scope**:
- The push check, the rebase check, the `gh` and unclear-command refusals of T380
- Any other gate rule

**Requirement Refs**: None — the repo has no `PRD.md`.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, under `[admin]`)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (N/A: no `PRD.md`)

---

## Dependencies & Reachability

**Depends on**: T380 (Done)

**Entry point**: `parked_blockers` in `.claude/hooks/pre_bash_block_unsafe_merge.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | With T901 parked and its branch cut from a `main` commit the task branch lacks, `git merge main` in the task worktree is not refused by the parked-ticket gate | "refuses `git merge main` into every task branch" |
| 2 | The same holds for `git pull . main` | same |
| 3 | Negative: merging a ref that carries a parked ticket's own commits is still refused (existing T380 tests pass unchanged) | "A parked ticket's own commits still never ship" |
| 4 | Negative: when local `main` itself holds a parked ticket's own commits, the `main` push is still refused | same |

---

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t401_main_into_branch.py .claude/hooks/tests/test_t380_parked_ticket.py .claude/hooks/tests/test_merge_gate_t210.py
```

### Evidence

> Filled at Stage 4/5 in `tasks/TASK_REVIEW_T401.md`.

---

## Approach

**Pattern reference**: `branch_carries_task_work` (merge-base held in `HEAD`).

**Vital slice**: for a merge or `git pull .`, a merge base that is already on the default branch is
not the parked ticket's own work. Pass the default branch as a second "held" ref from the parked
check only; other callers of `branch_carries_task_work` keep their behaviour.

**Cut list**: no change for push, rebase, or the other gates.

---

## Edge Case Checklist

- [ ] Local `main` holds a parked ticket's commit (merged before it was parked): merge of `main` into a branch ships nothing new to `main`; the push stays refused
- [ ] A git read that fails still refuses
- [ ] Every new condition has a test that fails without it

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | `branch_carries_task_work` optional `held` ref; the parked check passes the default branch for merge and pull |
| `.claude/hooks/tests/test_t401_main_into_branch.py` | new tests |
| `.claude/hooks/tests/merge_gate_guard.py` | add T401 to `AUTHORISED_TASKS` |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | no permission change; it holds uncommitted work |

---

## Completion Checklist

- [ ] Implementation done
- [ ] `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` run
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T401.md`
- [ ] `memory/MEMORY.md` updated

---

## Questions Log

- 2026-11-29 Remove T380 or narrow it? → narrow (Supervisor, under the user's "you have all right to do all the tasks, do not ask me")
- 2026-11-29 DEBATE Remove the whole parked-ticket gate, or narrow it so a commit already on the default branch is not a parked ticket's work for a merge or `git pull .` into a branch? → narrow (Advocate 1: narrow, option 2, `tasks/TASK_GUIDE_T380.md:39` puts weakening a merge gate check out of scope; Advocate 2: narrow, option 2, and test a `main` that carries a parked report; Advocate 3: narrow, option 2, the `main` push check against the remote stays the backstop) — agreement, decided by Decide rule 1 (T380 AC 5 is a user decision, `memory/decisions.md:3040`) ⚠ decided for you — please review
