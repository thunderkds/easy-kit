# TASK_GUIDE — T205: A verify pass counts only for the task's own code
**Date**: 2026-11-27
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
6. Read `memory/codebase-map.md`

If docs/legacy/ exists (legacy mode): also read `docs/legacy/risk-hotspots.md` and `docs/legacy/architecture.md`.

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, registered 2026-10-29 from the T203 security review:
> "The merge gate binds an `auto-run by hook` verify row to the branch being merged or pushed: the run record carries the branch (and worktree), and `pre_bash_block_unsafe_merge.py` accepts the row only when the record's commit is the head of that branch — not the head of whichever checkout holds the row; a decoy worktree's genuine pass no longer clears another branch's merge"

User, 2026-11-27: "let continuous to finish all tasks [admin]".

**Restated intent**:
> A Ready for Review task's verify pass clears a merge or push only when it was made for that task's own code.

**State on `main` at `a03dcb34`** (reproduced in scratch repos, 2026-11-27): T210 fixed the case where the merged branch names the task (`committed_verify_row` reads the branch tip). With a genuine pass in an unrelated worktree, the gate refuses `git merge feat/t900-x` but allows the same unverified commit through `git merge feat/unnamed`, `git merge <sha>`, `git pull . feat/t900-x`, and a later `git push origin main`. The cause is the working-tree read `has_filled_verify_row`, which checks the record against the head of whichever checkout holds the row.

**Out of scope**:
- Any weaker rule anywhere in the gate; any hook that returns `allow`
- The committed-row read for a resolved task branch (T210, T211), unchanged
- The reviewer check (T341), the companion rows (T190), the parked check (T380)

**Requirement Refs**: None — the repo has no `PRD.md`.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, under `[admin]`: it restates the board row)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (N/A: no `PRD.md`)

---

## Dependencies & Reachability

**Depends on**: T203 — the auto verify run records (Done)

**Entry point**: `has_filled_verify_row`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | With T900's branch unverified and a genuine T900 pass in an unrelated worktree, the gate refuses the merge under another branch name, by hash, by `git pull .`, and the default-branch push after it | "a decoy worktree's genuine pass no longer clears another branch's merge" |
| 2 | A pass in a working tree counts only when its commit is the code of the task's own branch: every known branch of the task is that code, or an older commit contained in it | "accepts the row only when the record's commit is the head of that branch" |
| 3 | The same rule binds a minimal-track `verify:` line and the user's `/verify` line | one gate, no side door |
| 4 | The refusal names the task, the branch and the verified commit | the user can act on it |
| 5 | Negative: a pass at the head of the task's own branch, also when later commits change only its report, still clears the same commands as today | no legitimate merge is newly refused |
| 6 | Negative: nothing the gate refused before is allowed now | out of scope |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | decoy pass, unverified `feat/t900-x`; the four commands of AC 1 | each refused | automated test, red on `main` first |
| 2 | pass at the task branch head, row only in the working tree | allowed as today | automated test |
| 3 | task branch one code commit past the pass | refused, branch and commit named | automated test |
| 4 | existing merge gate test files | green | test run |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T205.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T205.md`.

---

## Approach

**Pattern reference**: `branch_carries_task_work` in `.claude/hooks/pre_bash_block_unsafe_merge.py` — how the gate finds a task's branches (board row and worktrees), failing closed.

**Vital slice**: bind the working-tree read to the task's own branches. The design choices are settled by the Debate in `## Questions Log`.
**Cut list**: set by the Debate.

---

## Edge Case Checklist

- [ ] A task with no known branch
- [ ] Two branches named for one task, one stale
- [ ] The task branch is deleted after its merge and the row is still Ready for Review
- [ ] A git read that fails refuses
- [ ] A pass for a commit the checkout cannot resolve
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep README, `site/`, `docs/claude-md/`, comments and docstrings for how a verify row is accepted

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | bind the working-tree read; refusal text |
| `.claude/hooks/tests/test_t205_verify_row_branch.py` | new tests |
| `.claude/hooks/tests/merge_gate_guard.py` | add T205 to `AUTHORISED_TASKS` |
| `docs/claude-md/tracks.md` | one sentence where the gate's verify rule is stated |
| `site/docs.html` | change log line |
| Pre-existing pin tests | `merge_gate_guard.py` (authorised list: add T205); `tests/test_site_changelog.py` (change log line equals the board title); `tracks.md` byte pins (t324 and others): add text outside pinned blocks |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | no permission change; it holds uncommitted work |
| `.claude/hooks/pre_tool_sensitive_path.py` | T378 is open on it |

---

## Test Plan

Test first, in temporary git repos built like `test_merge_gate_t210.py`. Then run all merge gate test files.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run
- [ ] Lint passes
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T205.md`
- [ ] `Skill({ skill: "verify" })` run
- [ ] `memory/MEMORY.md` updated (if new patterns learned)
- [ ] Supervisor notified: task ready for Stage 4 review

---

## Questions Log

- 2026-11-28 DEBATE How does the working-tree read bind a pass to the task's own code? → (a) the task's local branches and the board row's branch (Advocate 1: (a), older ancestors only when the row names a branch; Advocate 2: (a), the rule as coded; Advocate 3: (a), with no unverified row-less branch covered by a newer one) ⚠ decided for you — please review
- 2026-11-28 DEBATE Should the change ship as built (no run-record field, merged-ref gap as a follow-up)? → ship as built (Advocate 1: ship as built; Advocate 2: ship as built; Advocate 3: ship as built) ⚠ decided for you — please review
