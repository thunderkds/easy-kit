# TASK_GUIDE — T389: What a merge brings in is the verified code
**Date**: 2026-11-28
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure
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

Board row, registered 2026-11-28 [admin] from the T205 Debate:
> "The merge gate never checks that the merged ref is the verified code: with a task verified at its branch tip, an unnamed branch one commit past it, or an older ancestor hash, still passes"

User, 2026-11-28: "just continous the work [admin]", then "continue".

**Restated intent**:
> When a command brings in commits of a task that waits in Ready for Review, it passes only when what it brings in is that task's verified code.

**Out of scope**:
- Any weaker rule anywhere in the gate; any hook that returns `allow`
- The reviewer check (T341), the companion rows (T190), the parked check (T380), the branch rule of T205
- Commits that reach `main` with no shared ancestry (cherry-pick, squash): record as a known limit

**Requirement Refs**: None — the repo has no `PRD.md`.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, under `[admin]`: it restates the board row)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (N/A: no `PRD.md`)

---

## Dependencies & Reachability

**Depends on**: T205 — a pass counts only for the task's own code (Done)

**Entry point**: `main` of `.claude/hooks/pre_bash_block_unsafe_merge.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | With T900 verified at its branch tip, merging a ref one commit past it (by name, by hash, `git pull .`) is refused | "an unnamed branch one commit past it" |
| 2 | Merging an older commit of the task's own work is refused | "an older ancestor hash" |
| 3 | The default-branch push that carries such an older commit is refused | "still passes" |
| 4 | Negative: the verified code, also with later report-only commits, still merges and pushes | no legitimate merge is newly refused |
| 5 | Negative: a ref that carries none of the task's commits is judged as before | scope |
| 6 | Negative: nothing the gate refused before is allowed now | out of scope |
| 7 | The refusal names the task, the ref and the verified commit; any git read that fails refuses | the user can act on it |

---

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py
```

### Evidence

> Filled at Stage 4/5 in `tasks/TASK_REVIEW_T389.md`.

---

## Approach

**Pattern reference**: `branch_carries_task_work` (merge-base of a ref and a task branch) and `_task_code_doubt` (T205).

**Vital slice**: refuse what carries a Ready for Review task's commits and is not its verified code. The design choices are settled by the Debate in `## Questions Log`.

---

## Edge Case Checklist

- [ ] A task branch stacked on another task's branch
- [ ] A merge of `main` into a task branch
- [ ] An octopus merge
- [ ] The task branch is deleted after its merge and the row is still Ready for Review
- [ ] A git read that fails refuses
- [ ] Every new condition has a test that fails without it (T205 learning)
- [ ] Stale references: grep `docs/claude-md/`, comments and docstrings

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | the incoming-ref check; refusal text |
| `.claude/hooks/tests/test_t389_merged_ref.py` | new tests |
| `.claude/hooks/tests/merge_gate_guard.py` | add T389 to `AUTHORISED_TASKS` |
| `docs/claude-md/tracks.md` | replace the sentence "The gate does not compare the merged ref with that commit." |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | no permission change; it holds uncommitted work |

---

## Test Plan

Test first, in temporary git repos built like `test_t205_verify_row_branch.py`. Then run the full hook suite on `main` and on the branch and compare failure names.

---

## Completion Checklist

- [ ] Implementation done
- [ ] `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` run
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T389.md`
- [ ] `memory/MEMORY.md` updated

---

## Questions Log

- 2026-11-28 DEBATE Which rule decides which incoming refs the gate refuses? → unsettled, parked (Advocate 1: judge refs and push side parents, cover by a waiting task or a branch-named task; Advocate 2: the same, and check closed-out Done tasks; Advocate 3: the same, and judge direct commits on main) ⚠ not decided — needs the user
- 2026-12-10 DEBATE Should the merged-ref check refuse a merge, pull or push it cannot read while a task waits with a pass, or judge it as before? → judge as before (Advocate 1: refuse, but only a command that can still write the default branch or `HEAD`; Advocate 2: judge as before, and offer a later ticket for unreadable pushes; Advocate 3: judge as before) ⚠ decided for you — please review (report `tasks/TASK_REVIEW_T389.md` on `fix/t389-merged-ref-v2`)
- 2026-12-10 DEBATE Should the one refused legitimate push (main fast-forwarded past the task's fork point) stay a stated limit, or trust the remote's `main`, the remote-tracking ref or the reflog? → keep the stated limit (Advocate 1: keep it; Advocate 2: keep it, `git ls-remote` is the only sound source and leaves an unpushed fork commit refused; Advocate 3: keep it) ⚠ decided for you — please review (report `tasks/TASK_REVIEW_T389.md` on `fix/t389-merged-ref-v2`)
