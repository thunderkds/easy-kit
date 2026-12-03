# TASK_GUIDE — T410: Auto verify, the merge gate and the close-out work from a ticket's own linked worktree
**Date**: 2026-12-03
**Complexity Level**: C3
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor writes the code, test first, in the task's worktree)
**Agent guide**: `agents/common-infrastructure.md`

> **Owner sign-off before the merge.** This task changes hooks in `.claude/hooks/`. The owner reads and signs off on the exact code commit before it is merged. No tag (`[ticket]`, `[admin]`), no passed auto verify and no reviewer PASS replaces that sign-off. A code or test change after it needs a new sign-off. Record it in `tasks/TASK_REVIEW_T410.md` with the date, the commit and the owner's exact words.

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/common-infrastructure.md` (C3: brainstorming is mandatory)
6. Read `memory/codebase-map.md` (C3)
7. Read the T203 entry in `memory/decisions.md` (why a linked worktree starts nothing today) and `docs/claude-md/tracks.md` `### Auto verify (Stop hook)`, `### Auto close-out`, `### Admin tag`, `### Session tags`

---

## Requirement (Pillar 1 — Adapt the requirement)

Approved by the owner on 2026-12-03 (passed on in the registering request): "auto verify, the merge gate and the close-out must work from a ticket's own linked worktree." Seen on 2026-12-03 in T143 and T144 of `easy-personal-mcp` and in T400 here:

1. `stop_auto_verify.py --start` in a worktree says "this checkout is a linked worktree; auto verify starts only from the main checkout's board - nothing started".
2. After a pass started from the main checkout, the gate in the worktree session says "T144 has no passed auto verify committed on T144 (a hook-written auto-run by hook row with its run record for that commit)".
3. The close-out says "Gate 5: no test run in memory/event-trace/T144.jsonl" because the test runs are in the worktree trace file.

**Restated intent**:
> A session that runs in a ticket's own linked worktree can start that ticket's auto verify, and the merge gate and the auto close-out find the run record, the test runs and the reviewer record that belong to that ticket, whichever of the two checkouts (main, or the ticket's own worktree) wrote them. No check becomes weaker for any other task or worktree.

### Causes, checked in the code on 2026-12-03 (`main` at `1f471b1a`)

The common cause: each hook takes its project root from `project_root()` (`.claude/hooks/lib/project_root.py:28`), which is `$CLAUDE_PROJECT_DIR`. In a session that runs in a worktree that is the worktree, so the two checkouts keep separate evidence.

| # | Cause | Where | How it was checked |
|---|-------|-------|--------------------|
| 1 | **Confirmed.** `--start` and the Stop hook return early when `linked_worktree(ROOT)` is true. It is on purpose (T203 Stage 4 P2): the worktree's `PROJECT_KANBAN.md` is a branch copy and may be stale | `.claude/hooks/stop_auto_verify.py` `linked_worktree`, `WORKTREE_NOTE`, `stop_hook`, `start_one`; pinned by `tests/test_auto_verify.py` `test_t203_p2_the_hook_in_a_linked_worktree_starts_nothing` | read; the exact line is also quoted in `tasks/TASK_REVIEW_T359.md` |
| 2 | **Confirmed.** The run record is stored under `<anchor base>/<repo slug>/verify-runs/`, and the slug starts with the **folder name** of the root. The run writes it with the main checkout's root; the gate in a worktree session reads it with the worktree's root, so it looks in another folder | `lib/trace_chain.py` `_formula_slug`, `repo_slug`; `lib/verify_record.py` `record_dir`, `write_record`, `read_record`; `pre_bash_block_unsafe_merge.py` `_auto_row_confirmed_at` (`read_record(ROOT, …)`), reached from `admin_refusal` | `_formula_slug` was run on both roots: `personal-agentic-claude-843e0f45` for the main checkout, `T400-843e0f45` for T400's worktree. `easy-personal-mcp` `tasks/TASK_REVIEW_T144.md` line 39 records the refusal, with the pass committed |
| 3 | **Confirmed.** The detached run has the main checkout as its root, and the close-out asks the gate's `trace_shows_verification`, which reads only `<ROOT>/memory/event-trace/<ID>.jsonl`. The trace writer of a worktree session writes to the worktree's own copy; the folder is gitignored, so a commit never carries it over | `lib/auto_closeout.py` `evidence_gaps`; `pre_bash_block_unsafe_merge.py` `TRACE_DIR`, `trace_shows_verification`; `post_tool_trace.py` `TRACE_DIR`; `.gitignore` `memory/event-trace/` | T400: the main trace has 1 line and no test run; the worktree trace has 213 lines, 28 of them name `pytest`. T144: the main checkout has no `T144.jsonl` at all |

**Found while checking, same root cause (read from the code, not run):**

- **The reviewer record.** `trace_shows_review` reads `ReviewerDone` records only from `<ROOT>/memory/event-trace/`, and checks each against an anchor file that is also under the root's slug (`_reviewed_commits`, `anchor_path(ROOT, …)`). So a merge from the main checkout should not find the reviewer of a ticket built in a worktree session (T400: 0 such lines in main, 8 in the worktree). A trace file must be checked with the anchors of the checkout that wrote it.
- **Other readers of the run record in the gate**: `_closed_out_since`, `_stamped_start_since` and `_pass_recorded_since` all use `read_record(ROOT, …)` or `record_path(ROOT, …)`.
- **The board.** The gate's `_ready_for_review`, `_session_holds` and `_closed_out_since` read `<ROOT>/PROJECT_KANBAN.md`, the close-out moves the row in the main checkout's board, and a worktree session edits its own copy.
- **A trap.** `verify_record.same_code` lets only the report file change after the verified commit. If the close-out moved the row in the worktree's `PROJECT_KANBAN.md` and the session then committed it, the pass would no longer count for the new head.

**Not explained here:** T143's pause line also says "the verify result is not confirmed by its run record" and names blank test and UI rows. `tasks/TASK_REVIEW_T143.md` line 28 blames the guide's `### Evidence` text for the blank rows. The record reason was not traced. Check it during the work; if it has another cause, report it and do not widen this task. The copies of the hooks in `easy-personal-mcp` differ from the ones here, so reproduce each failure here first.

**Out of scope**:
- Starting a run for any other task than the worktree's own, and the Stop hook for every task on a worktree's stale board
- T389 (the merged ref is the verified code) and T408 (a broken `board.json`)
- Who may merge or push: the tag rules stay as they are
- Moving or rewriting evidence that already exists, and the already closed tickets T143, T144 and T400
- `.claude/settings*.json`; the copies of the hooks in other projects (they get the fix by the kit's update)

**Requirement Refs**: none. The kit has no single PRD, and no PRD in `docs/prd/` covers auto verify (`PROJECT_SPEC.md` `## Readiness`). The authority is the owner's approval above.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the owner's request (the owner let T410 start with this guide, 2026-12-03)
- [x] Domain terms align with the `PROJECT_SPEC.md` glossary (Auto verify, Auto close-out)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] Requirement Refs: none, with the reason above
- [x] Decision D1 (see Approach) is settled and written here: option A, the owner, 2026-12-03 ("yes to all")

---

## Dependencies & Reachability

**Depends on**: None
> T389 and T408 change the same gate file. Check their state at the start, and do not run two of the three at once.

**Entry point**: `stop_auto_verify.py --start`

---

## Acceptance Criteria

"Own worktree" of a task = the linked worktree of the same repository that the trusted rule of T203 picks: the branch on the task's board row, or else the one worktree whose branch names the task. With none or several there is no own worktree.

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | From the ticket's own linked worktree, `--start <ID>` with the ticket at Ready for Review starts exactly one run, on that worktree's head commit, and prints the log path | failure 1 |
| 2 | From a linked worktree, `--start` for a task whose own worktree is another one, or that has none, starts nothing and says why in one line. The Stop hook in a linked worktree never starts a run for another task because of its stale board copy | failure 1, the T203 rule kept |
| 3 | One task and commit is run once, also when `--start` is called from both checkouts | failure 1 |
| 4 | After a pass with the row committed on the task branch, the gate finds the run record from a session in the own worktree and from one in the main checkout, whichever of the two started the run. The message of failure 2 does not appear | failure 2 |
| 5 | The close-out, and the gate's Ready for Review check, count a real test run in the task's trace in the main checkout or in the task's own worktree. The message of failure 3 does not appear | failure 3 |
| 6 | The gate finds the `ReviewerDone` record in the trace of either of those two checkouts, with its hash chain and the anchors of the checkout that wrote it intact | same root cause; without it the merge is still refused |
| 7 | End to end: a ticket worked only from its own worktree goes from Ready for Review through auto verify and the close-out to Done and to a merge the gate allows, with no hand edit of a row, a trace, a record or `.claude/hooks/.state/`. Committing the result and the moved row does not undo the pass | "must work from a ticket's own linked worktree" |
| 8 | Still refused: no test run in either trace; a test run or a reviewer record only in another task's worktree, or in a decoy worktree whose branch name holds the ID while the board row names another branch; a worktree of another repository; a record for another task, commit or session; a record with verdict fail or blocked; a reviewer record with a broken chain or no anchor | no check becomes weaker |
| 9 | Work from the main checkout only behaves as before, also in a project with no linked worktree, with no git, and when git fails or times out (then only the hook's own root is read) | no regression |
| 10 | Existing records stay readable: the pinned slugs of T369 are not changed or rewritten | no lost evidence |
| 11 | The owner's sign-off on the exact code commit is recorded in `tasks/TASK_REVIEW_T410.md` before the merge | the task changes hooks |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | a scratch repository with a main checkout and one linked worktree; a stub `claude` that answers PASS; the real hooks run as their own processes, `CLAUDE_PROJECT_DIR` set to the worktree and then to the main checkout | AC 1, 3, 4, 5, 6: run started, record found, row moved, merge allowed | automated test, red first with the three exact messages |
| 2 | the same with a decoy worktree, another task's worktree, and another repository | AC 2, 8: nothing started, gate refuses, row not moved | automated test |
| 3 | the same with no worktree, no git, a git that fails | AC 9: same output as before | automated test and the existing suites |
| 4 | one whole ticket in a scratch repository, every step from the worktree | AC 7 | automated test |

### Verification Command (exact, runnable)

```bash
python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_t410_own_worktree_evidence.py tests/test_auto_verify.py .claude/hooks/tests/test_merge_gate_evidence.py .claude/hooks/tests/test_merge_gate_t210.py .claude/hooks/tests/test_t369_stable_slug.py tests/test_hooks_from_plugin.py -q -p no:cacheprovider
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T410.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T410.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/lib/auto_mode.py` `find_for_task` — it picks the task's worktree by the board row's branch and never by the order of `git worktree list`; and `_worktree_tasks` in `.claude/hooks/pre_bash_block_unsafe_merge.py` (T400) for the own-worktree rule in the gate.

**Vital slice**: one shared helper in `lib/` that gives, for a task, the roots whose evidence counts (the main checkout and the task's own worktree), used by the run record, the test-run check and the reviewer check; then `--start` from the own worktree.
**Cut list**: no merge or copy of trace files; no new store; no change of the slug formula; no start of other tasks from a worktree; no search of every worktree.

**Recommended direction, to test in the mandatory brainstorming:** read from both roots, and keep each writer where it writes today. A trace line is chained and anchored under its own checkout's slug, so moving the writer would break existing chains. For run records, let the run always write under the main checkout's root, as today, and let the readers resolve the main checkout from git.

**Decision D1 — which board counts when `--start` runs in the own worktree. SETTLED: option A.** The owner decided it on 2026-12-03 ("yes to all"): T410 may start, and for `--start <ID>` only, the own worktree's board row for that one ticket counts as Ready for Review, as option A below describes it. Any other choice about trust, or about what a gate accepts, goes to the owner as a question with a recommendation.
- **A (recommended):** for `--start <ID>` only, the own worktree's board row for that one ticket counts as Ready for Review. The task's branch is still confirmed against the main board's row when that row names one. The close-out must then move the row in a way that AC 7 allows (see the trap above).
- **B:** the main checkout's board stays the only authority and `--start` from a worktree reads it. Smaller, but a worktree session must first get a commit on `main` that moves its row, which is the hand-work this ticket removes.

### The owner's answers of 2026-12-03 ("yes all", to the three trust questions this session asked)

- **T1 — the moved board row.** The gate may still accept a pass after the board row is committed, only if nothing in `PROJECT_KANBAN.md` differs except this ticket's row and the `Last updated` line, and the row is in Done and ends with the close-out's own note for that exact commit.
- **T2 — which copy of the hook runs.** The main checkout's copy of the hook does the verify run, as today. If it is missing, nothing starts.
- **T3 — the allowlist.** T410 may be added to the list in `.claude/hooks/tests/merge_gate_guard.py`, and the second test that repeats the list (`test_merge_gate_guard.py`) may change. This is not the sign-off on the final code commit.

---

## Brainstorming (C3, 2026-12-03, tier Deep)

Kept here and not in `docs/brainstorming/`, because this guide is the file the task may change. Checked by reading the code, not by a run: the tests come first and prove each cause.

**The problem.** Two checkouts of one repository each write their own evidence. The readers look in one of them. The readers must find both, and must not start to accept a third.

| Option | What it does | For | Against |
|--------|--------------|-----|---------|
| A — read from both roots (chosen) | One helper names the roots that count: the main checkout and the task's own worktree. Each writer stays where it is. Run records always live under the main checkout's slug | No chain or anchor moves, no migration, main-only work is unchanged | Each reader must be changed by hand |
| B — write everything in the main checkout | The trace writer and the reviewer hook resolve the main checkout first | One place to read | Splits existing chains; two sessions write one file; the writers are not in this guide's file list |
| C — search every worktree | The readers read all worktrees | Shortest code | A decoy worktree or another task's worktree becomes evidence: AC 8 fails |

**Why A might fail, and the answer.**
- *The wrong worktree is picked.* The branch on the main board's row decides. With no branch there, exactly one worktree may name the task. Two rows with two branches, or two worktrees that name the task: none.
- *The wrong anchors are read.* A trace file is checked with the anchors of the root it was found in, never with the hook's own root.
- *The environment redirects git.* The lookup drops every `GIT_*` variable.
- *The worktree list lies* (a removed folder, another repository in its place, a newline in a path). The chosen folder must itself say that it is a linked worktree of the same common git folder and is on that branch.
- *A resumed session gets its tag back.* `resume_mark_path` shares `record_dir` with the run records. `record_dir(root)` therefore stays as it is, and only the record functions resolve the main checkout.
- *The Stop hook starts runs from a stale board.* It stays refused in a linked worktree, for every task. D1 is for `--start` only.

**50% check.** No new module, no new argument for the detached run (one environment variable names the board, set by `start()` only), no new store. `--start` hands the run to the main checkout, so the log, the lock, the record and the close-out already have the right root.

**Which board the close-out moves.** The one the run was started from: the main checkout's for a run started there (as today), the own worktree's for a run that `--start` began there. Never both, and never a row in another lane. A fallback from one board to the other was dropped: it could move a row that the user had pulled back on the main board during the run.

**Known limit of that rule.** A run started in the own worktree does not look at the main board's lane: there the row is normally still in Todo or In Progress. A user who pulls the row back on the main board only does not stop the move in the worktree.

**A plugin install** has no copy of the hook in the main checkout. By answer T2 nothing then starts from a worktree; `--start` in the main checkout works as today.

**A pass of the user's own `/verify`** (T250, T308) has no close-out, so answer T1 does not cover it: a board change still undoes that pass.

**The Stop check** (`stop_auto_mode_check.py`) needs no change: it checks the work of its own session, whose trace is in its own root. It asks the gate's `trace_shows_verification`, so one thing is stricter (review round 1, finding 2): a session in a linked worktree that is **not** the task's own one no longer proves the test run with its own trace. AC 8 asks for exactly that ("a test run … only in another task's worktree"), so it stays. The way out is a branch that names the task, or the branch on the main board's row.

**Next actions.** Red tests for the three messages, the reviewer record, T1, T2 and AC 8; then the helper; then each reader.

---

## Questions Log

- 2026-12-03 DEBATE on which board does the auto close-out move the row → A: the board of the checkout the run was started from, and no other (Advocate 1: A; Advocate 2: A; Advocate 3: A) ⚠ decided for you — please review (reports/question_T410_20261203T183212.html; the Advocates could see that the code and the guide already chose A)

---

## Edge Case Checklist

- [x] The row is Ready for Review in the worktree and Todo or In Progress in the main checkout, and the other way round
- [x] A worktree with a detached HEAD, a removed worktree, a prunable entry in `git worktree list`
- [x] A worktree folder named like the main checkout (the same slug), and two worktrees with the same folder name
- [x] A symlinked worktree path and a path with a space
- [x] The kit run as a plugin, and an online board (`.claude/board.json`): a plugin has no copy of the hook in the main checkout, and an online board's cache is not in a new worktree; nothing starts from the worktree in both, with one line that says why
- [x] `GIT_DIR`, `GIT_WORK_TREE` and `GIT_COMMON_DIR` in the environment do not redirect the root lookup
- [x] The run's lock file `.claude/verify-runs/<ID>-<commit>.log` is one file for both checkouts (AC 3), and the log path in the row can be followed from both: the path in the row is relative to the main checkout (`docs/claude-md/tracks.md` says so), and `--start` in the worktree prints the absolute path
- [x] The main checkout is on another branch, or has uncommitted work of other sessions: the close-out touches only this ticket's row
- [x] The Stop check `stop_auto_mode_check.py` reads the same trace folder (`TRACE_DIR`): no change needed, see Brainstorming
- [x] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [x] Stale references: grep the repo for "main checkout's board only", "linked worktree" and "start nothing" (`docs/claude-md/tracks.md`, the module docstrings, `PROJECT_SPEC.md` glossary, `site/`, `memory/`)

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/lib/` (a helper in an existing module, or one new module) | the roots whose evidence counts for a task |
| `.claude/hooks/stop_auto_verify.py` | `--start` from the own worktree; the refusal stays for every other case |
| `.claude/hooks/lib/verify_record.py` | the record is found from both checkouts |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | `trace_shows_verification`, `trace_shows_review`, `_reviewed_commits` and the run record readers use those roots |
| `.claude/hooks/lib/auto_closeout.py` | the test-run check, and the board row per D1 |
| `.claude/hooks/tests/test_t410_own_worktree_evidence.py` | new tests, written first |
| `docs/claude-md/tracks.md`, `PROJECT_SPEC.md` (glossary: Auto verify, Auto close-out) | the new rule |
| `.claude/hooks/tests/merge_gate_guard.py`, `.claude/hooks/tests/test_merge_gate_guard.py` | T410 on the allowlist (answer T3) |
| `tasks/TASK_REVIEW_T410.md`, `PROJECT_KANBAN.md` (this row), `memory/` | the flow's own records |
| Pre-existing pin tests | `tests/test_auto_verify.py` `test_t203_p2_the_hook_in_a_linked_worktree_starts_nothing` (narrow: `start` from the own worktree now starts; `stop` and other worktrees stay refused); the gate-unchanged tests, which share `.claude/hooks/tests/merge_gate_guard.py` (add T410 by name, with the owner's approval): `test_merge_gate_is_untouched`, `test_ac4_merge_gate_file_is_unchanged`, `test_ac7_every_gate_commit_since_the_base_names_an_authorised_task`; `test_t369_stable_slug.py` must stay green unchanged. Find the rest before work starts: grep `.claude/hooks/tests/` and `tests/` for the changed names |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json` | the owner's; it also has uncommitted changes of others |
| `~/.claude/harness-anchors/**` | agents are denied there; tests use `CLAUDE_TRACE_ANCHOR_DIR` with a temporary folder |
| `.claude/hooks/.state/**`, any existing `memory/event-trace/*.jsonl` | live state and evidence, never edited by hand |

---

## Test Plan

Test first. Build a scratch repository with a main checkout, the ticket's own worktree, another task's worktree and a decoy. Run the real hooks as their own processes with a stub `claude` and a temporary `CLAUDE_TRACE_ANCHOR_DIR`. First reproduce the three messages word for word, then make them pass. Keep the negative cases (AC 8) in the same file. The two roots must be really separate folders: a test that shares one root cannot show this defect (`memory/learnings.md`, T047). Then run the full suites.

Until this task is merged, its own ticket has the same defect: auto verify is started from the main checkout, and the close-out may pause. Do not work around a refusal; report its exact text.

---

## Completion Checklist

- [x] D1 settled and recorded before the first code (option A, 2026-12-03)
- [x] Implementation done
- [x] Self-review: `Skill({ skill: "code-review" })` run
- [x] Security review: `Skill({ skill: "security-review" })` run (High risk)
> The rows below are closed in `tasks/TASK_REVIEW_T410.md`, not here: a change to this guide after the review makes the reviewer record stale.

- [ ] Fresh `Reviewer: T410` on the exact final commit
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T410.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] Auto verify passed on that code
- [ ] **Owner sign-off on the exact code commit recorded, before the merge**
- [x] `memory/MEMORY.md` updated
- [ ] Supervisor notified: task ready for Stage 4 review
