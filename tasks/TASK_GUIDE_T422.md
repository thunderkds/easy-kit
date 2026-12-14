# TASK_GUIDE — T422: Gate scope — a merge is judged on its own ticket, and a ticket may merge the default branch into its own branch
**Date**: 2026-12-14
**Complexity Level**: C3
**Risk Level**: High
**Priority**: P1
**Assigned agent**: implementer (the Supervisor codes; Gate 1)
**Agent guide**: `agents/implementer.md`
**Analysis model**: Fable (`claude-fable-5-2`), for every `Reviewer: T422` spawn
**Parent**: T415 (split by the owner, 2026-12-14: "Sub-tickets T422-T425"). Plan: `docs/brainstorming/BRAINSTORMING_LOG_T415.md` on `feat/t415-full-automation` (`9724aa2e`), items 2, 3, 5, E3 and AC 8.
**Branch / worktree**: `feat/t422-gate-scope` in `../wt-T422`, based on `upgrading` (`ad29b8cb`). Merge target: `upgrading` only, never `main`.

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`); read `memory/MEMORY.md` in full only if your work reaches what the slice misses
3. Read this file completely
4. Read `agents/implementer.md` (or `agents/reviewer.md` for a reviewer)
5. Apply the C3 process from the Complexity matrix in your role guide
6. Read `memory/codebase-map.md`
7. Read the T415 analysis, sections 0, Item 2, Item 3, Item 5, E3, AC 8: `git -C ../wt-T415 show feat/t415-full-automation:docs/brainstorming/BRAINSTORMING_LOG_T415.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

From the owner's T415 items (2026-12-12), slice 1:
- **Item 3:** "The gate judges only the ticket being merged: an old ticket's fail row must not block an unrelated merge."
- **Item 5:** "The gate lets a ticket merge `main` into its own branch." Scope (owner, 2026-12-14): the default branch only (`EASY_KIT_DEFAULT_BRANCH`, default `main`); merging `upgrading` into a ticket branch still needs the owner.
- **Item 2:** the gate finds the verify record of a ticket that ran in its worktree (done by T410; T422 names its tests, AC 7).
- **E3:** "T413 is not the task of the `[admin]` request" until the owner typed "merge T413 [admin]". Probable cause: the loop binding reads the row only from the main checkout's board, while since T410 the close-out moves it on the ticket's worktree board.

**Hard rule (owner):** "No check may be removed or weakened: a hook may stop asking a person (item 4), but it must still refuse when review, verify or tests have not passed."

**Owner leave:** "Allow for T413-T415" for `.claude/hooks/` and `.claude/settings*.json`, extended by the owner on 2026-12-14 to T422-T425, for those tickets only ("The owner answered Q187 with option 1 … extends the hook leave from T413-T415 to T422-T425, for those tickets only"). T422 adds its ID to `OWNER_ALLOWED_HOOK_TASKS` (`tests/test_t356_middle_track.py`) and to `AUTHORISED_TASKS` (`.claude/hooks/tests/merge_gate_guard.py` + its pin) in its first hook commit.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] The analysis maps items 2, 3, 5 and E3 to code with path:line (BRAINSTORMING_LOG_T415.md)
- [x] Each change below names its red test
- [x] Each change states the refusal it keeps; none removes a refusal for unreviewed, unverified or untested code

---

## Dependencies & Reachability

- Builds on T410 (`am.evidence_roots`, `am.own_worktree`), T348 (`LOOP_BOUND`), T250 (`session_owned_in_progress`), T401 (default-branch commits are nobody's), T389 (rule A), T341, T295.
- Reachable by the PreToolUse Bash hook `.claude/hooks/pre_bash_block_unsafe_merge.py` (`.claude/settings.json`, `hooks/hooks.json`).

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to |
|---|----------------------|-----------|
| 1 | A `git merge` under any `[admin]` binding of task A (named, guide, short yes, loop): another ticket B's In Progress or Ready for Review row (with no pass or a fail row) does not refuse it, unless the merge may carry B's commits (`branch_carries_task_work` True, which is True on any doubt). Pushes keep the T348 rule (decided at Stage 3: the T348/T380 pins keep a ticket the session did not hold blocking the `main` push); the loop judges a task-branch push against the local default branch, not HEAD (from its own worktree HEAD is the pushed branch; review round 1, F3) | item 3, E2 |
| 2 | A's own checks all stay: A In Progress, A's verify `fail`/missing/uncommitted, rule A, no reviewer record on the merged code, no test run: each still refuses | hard rule |
| 3 | E3, not built (decided at Stage 3, see Approach 2): with the row In Progress on the main board, the task's own In Progress check refuses its merge whatever the binding reads; with the row in Ready for Review or Done on the main board, the loop already binds (`test_t317_fix_round.py` `test_r4_control_*`, `test_t354_*`). No test added | E3 |
| 4 | `git merge [--no-edit\|--no-ff\|--ff-only] <default branch>` run in the session's own ticket's worktree (or the main checkout with that branch checked out) is allowed with no prompt, tagged or untagged, when the session worked on that ticket or the `[admin]` request names it | item 5, E1 |
| 5 | Still refused: the same command in another ticket's worktree the session never worked on; `git merge <other task branch>`; `git merge main <other>` (octopus); `git merge upgrading`; `git pull`; a chained command; and, after an update merge, the merge of the ticket until a fresh reviewer record and auto verify pass cover the new tip | item 5, hard rule |
| 6 | A `git merge` that brings in a task branch whose own lines (`the added lines of git diff -U0 --text HEAD...<branch>`) hold a leftover conflict marker is refused; a git error in that check refuses too | item 5 ("with conflicts left in") |
| 7 | AC 2 of T415: from the main checkout the gate finds the verify record of a ticket that ran in its own worktree, and refuses when the record is gone: covered by T410's tests, named here (`test_t410_own_worktree_evidence.py` `test_ac4_the_gate_finds_the_record_whoever_started_the_run`, `test_ac8_a_fail_or_blocked_run_counts_for_nothing`, `test_ac8_a_record_for_another_task_commit_or_session_is_refused`); T422 adds no copy (review F8) | item 2 |
| 8 | Differential run: the old gate (`ad29b8cb`) and the new gate over the existing gate suites' command events: every "old block, new allow" event is one of the named new shapes, and none had an old reason of no pass, uncommitted row, rule A, no reviewer record, no test run, failed row of the merged task, parked, failed score | hard rule |
| 9 | Full suite passes (known board-reading failure `test_find_kanban_section_on_real_current_board` excepted) | regression |

---

## Evaluation & Acceptance

### Success Criteria

| # | Given | Expect | How |
|---|-------|--------|-----|
| 1 | A verified + reviewed; B In Progress, worked on by this session; `merge A [admin]` | allowed (red today: "Tasks still In Progress: T952") | test |
| 2 | A's branch cut from B's branch | refused | test |
| 4 | `git merge main` in A's own worktree, A worked on | allowed (red today: "main names no single task") | test |
| 5 | A's tip holds `<<<<<<<` / `>>>>>>>` lines | refused | test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q .claude/hooks/tests/test_t422_gate_scope.py
```

### Evidence

> **Moved.** See tasks/TASK_REVIEW_T422.md.

## Demonstration

See `tasks/TASK_REVIEW_T422.md` (BEFORE: the red runs of the new tests against the gate at `ad29b8cb`).

---

## UI / Design Acceptance Criteria

N/A: no UI component (hook, tests and docs only).

---

## Approach

From the analysis (options 3-A, E3 with 3-A, 5-A, the conflict-marker refusal, 2-A):

1. **Bound task for every `[admin]` merge (3-A).** `admin_refusal` sets the bound scope for a merge under the named, guide, short-yes and loop bindings, with "others" = every other ticket. `_gate` drops another ticket's row from the In Progress and Ready for Review checks only when `branch_carries_task_work` is False for it. Pushes keep the T348 rule (loop only, held tickets only), with a task-branch push judged against the local default branch (review F3). The cap of 3 stays on the loop binding. Untagged sessions keep T250 (3-B is cut).
2. **E3: not built.** The two-board read was planned for the loop binding. It cannot change a result: when the main board shows the row In Progress, the pipeline gate refuses the task's own merge ("Tasks still In Progress: <ID>") whatever the binding reads; when it shows Ready for Review, or Done with the close-out note, the loop binds already. Reading a worktree board to drop the task's own In Progress row would weaken a check (hard rule). The other cause of E3 (a verify run started in an earlier session; T317 R1 needs this session's own `--start`) is the owner's rule and stays.
3. **Update merge (5-A).** One new allowed shape, read before the "names no single task" refusal and the untagged In Progress check; all conditions in AC 4 must hold, else the command is judged as today. Under a tag, `_admin_repo_refusal`, the one-git-command rule and the `-c` rule still apply. Nothing reaches the default branch; the new merge commit makes the old pass and reviewer record not cover the tip, so the later merge of the ticket is refused until both are renewed.
4. **Conflict-marker refusal.** For each task branch a `git merge` brings in, refuse when the added lines of `git diff -U0 HEAD...<branch>` (read as bytes) hold an opening `<<<<<<<` or closing `>>>>>>>` line; a git error refuses (review rounds 1-3). Merges only: a `[admin]` push of the default branch needs the session's own merge, which this check already judged. Only adds a refusal.
5. **Tests:** `.claude/hooks/tests/test_t422_gate_scope.py`, with the T410 `World` and the `test_merge_gate_t210.py` fixtures; the differential harness in the same file (old gate via `git archive ad29b8cb .claude/hooks`).
6. **Docs:** `docs/claude-md/tracks.md` `### Admin tag` and `### Session tags` (the update merge; another ticket's row; the two boards).

### Cut list

3-B (untagged sessions drop T250) · 5-B (reuse the old review after a clean update merge) · the integration branch setting (owner: default branch only) · `git merge --continue` under a tag (stays refused; conclude with `git commit`) · `git pull` under `[admin]`.

---

## Edge Cases

1. B's branch is unknown, or a ref is missing: `branch_carries_task_work` returns True, so B still blocks.
2. The update merge stops on a conflict: the resolution is a `git commit`; the conflict-marker refusal catches markers left in.
3. `EASY_KIT_DEFAULT_BRANCH` names a missing branch, or a tag or `refs/<name>` shadows its name: no update-merge shape; judged as before (review F2, F7).
4. The session's worktree has the default branch checked out: not a ticket branch; judged as today.

---

## Questions Log

- 2026-12-14 Q (Supervisor to owner, T415): split; item 6; item 5 scope. A (owner): "Sub-tickets T422-T425 (Recommended)"; "Resolver script (Recommended)"; "Default branch only (Recommended)".
- 2026-12-14 (owner): hook leave extended to T422-T425, for those tickets only.
- 2026-12-14 DEBATE Should the `[admin]` loop binding also read the task's own worktree board (E3)? → no (Advocate 1: no worktree read; Advocate 2: no worktree read; Advocate 3: no worktree read; all: it only turns a refusal into an allow for a main row in Todo, missing or Done without a note) (Advocate calls: `memory/event-trace/T422.jsonl`, main checkout)
- 2026-12-14 DEBATE Should the bound scope (every other ticket, every `[admin]` binding) cover merges only, or also the task-branch push and the `main` push? → merges only; the loop sets no bound scope for a task-branch push (Advocate 1: merges and the `main` push; Advocate 2: merges and the `main` push; Advocate 3: merges and the `main` push; all three: never the task-branch push, whose carry check compares the branch with itself) ⚠ decided for you — please review (Advocate calls: `memory/event-trace/T422.jsonl`, main checkout)
