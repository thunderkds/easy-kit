# BRAINSTORMING_LOG — T415: full automation, the flow runs end to end without the owner

**Date**: 2026-12-14 · **Model**: Fable (`claude-fable-5-2`) · **Base read**: `feat/t415-full-automation` at `9d3d3a77` (= `upgrading` `ad29b8cb` + the guide commit)
**Scope**: analysis only. No code, no test, no commit. Every `path:line` below is at `9d3d3a77`.
**Hard rule used as the filter for every option**: a hook may stop asking a person; it must still refuse when review, verify or tests have not passed. An option that drops or narrows a refusal is marked **WEAKER** and is not recommended without the owner.

Short names: gate = `.claude/hooks/pre_bash_block_unsafe_merge.py`; verify hook = `.claude/hooks/stop_auto_verify.py`; Stop check = `.claude/hooks/stop_auto_mode_check.py`; `vr` = `.claude/hooks/lib/verify_record.py`; `am` = `.claude/hooks/lib/auto_mode.py`; tracks = `docs/claude-md/tracks.md`.

---

## 0. Findings that change the guide (read first)

1. **Item 6 as written (a `.gitattributes` `merge=` line) collides with a refusal that exists.** There is no `.gitattributes` in the repo today. The gate refuses every `[admin]` merge and push while any `.gitattributes` of the checkout or `.git/info/attributes` holds `merge=`, `filter=` or `diff=` (gate:1642-1643 `ADMIN_ATTRIBUTE_PATTERN`, gate:2029-2076 `_sets_a_driver` / `_admin_attributes_refusal`, called by `_admin_repo_refusal` gate:2078-2097 from `admin_refusal` gate:2902). tracks:1042-1043 names the built-in `merge=union` as refused on purpose; `test_admin_repo_allowlist.py:324` pins `merge=union` in `BAD_ATTRIBUTES`. So adding `PROJECT_KANBAN.md merge=union` would stop every `[admin]` merge: the opposite of the goal. See item 6.
2. **E3 has a probable code cause, not only a wording one.** The session-loop binding reads the task's row only from the board of the hook's own root: `_ready_for_review` (gate:2805-2814) and `_closed_out_since` (gate:2730-2755) both open `KANBAN` = `ROOT/PROJECT_KANBAN.md` (gate:103). Since T410 the close-out moves the row "on the board the run was started from" (verify hook:28, `ac.close_out(... board_root=os.environ.get(BOARD_ENV))` verify hook:627-628), which is the ticket's own worktree. A session rooted in the main checkout then sees the row still In Progress on its own board, the loop binds nothing, and the refusal is the E3 text (gate:3032-3034). T410's end-to-end test only covers the named form (`[admin] merge T951`, `test_t410_own_worktree_evidence.py:447`). Not yet reproduced: the red test in slice A decides.
3. **`git merge main` into a task branch is refused in every mode, not only under `[admin]`.** Under a tag: gate:2908-2912 then gate:2959-2961 ("main names no single task", E1). Without a tag: `merge_brought_task_ids` returns None for a branch that names no task (gate:1476-1478), so `session_owned_in_progress` keeps every In Progress row (gate:1537-1539), the ticket's own row included (seen on T389: `tasks/TASK_REVIEW_T389.md:39`).
4. **Item 2 is done by T410** (details in item 2). Only a named regression test is left.
5. **Item 1 is mostly done by T403**; what is left moves a pin that the owner set on 2026-11-30 (item 1).
6. **AC 9 names `reset --hard`, `branch -D`, `clean -f`: no hook in `.claude/settings.json` asks for them today** (`permissions.ask` is empty; `deny` holds only the anchors and transcripts rules; the `git-guardrails-claude-code` hook is not wired). Force push is refused under `[admin]` (gate:2923-2927). Secrets go through `pre_tool_sensitive_path.py`. So AC 9 can be proven for force push and secrets, and only by a doctrine pin (`### Stops that stay`, tracks:684-700) for the other three. Owner question Q5.
7. **A clean merge into the default branch is the only one `[admin]` may push** (tracks:904-915: one merge commit whose tree equals `git merge-tree --write-tree`; "a merge that resolves a conflict is yours to push"). So the conflict must be resolved on the ticket branch (update from the default branch, resolve, re-review, re-verify), and the merge into the default branch is then clean. This is why item 5 is the centre of the goal.

---

## Goal — AC 7: one ticket end to end, zero owner prompts

**Current behaviour.** The pieces exist one by one: reviewer record (gate:3084-3109, `review_blockers` gate:3266-3304), auto verify from the own worktree (T410), `[admin]` merge (gate:2842-3046). The chain breaks at four places: the update from the default branch (E1, finding 3), another ticket's row (E2), the loop binding across two boards (E3, finding 2), and the hand reset after `blocked` (E4). No test runs the whole chain; the nearest is `test_ac7_a_whole_ticket_from_its_own_worktree` (`test_t410_own_worktree_evidence.py:430-447`), which has no update from `main` and no conflict.

**Already done?** No.

**Ways to prove it.**
- **G-A (recommended): extend the T410 `World` harness** (`test_t410_own_worktree_evidence.py:94-236`). It builds a scratch repo with a main checkout and the ticket's own linked worktree, copies the real hooks into it, and runs each hook as its own process. Risk: none to a refusal; it runs real hooks. Cost: slow (about 0.5 s a case).
- **G-B: a mocked gate (import the module, monkeypatch git).** Faster. Risk: it proves the mock, not the chain; T389's nine review rounds came from cases a mock would not build. Not recommended.

**Harness sketch (`tests/test_t415_full_automation.py`).**
- Temp repo: `World(tmp)`; ticket `T951` on `feat/t951` in `wt-t951`; a second ticket `T952` In Progress with its own branch and worktree.
- Session: one transcript file with exactly one human entry, the session tag (`[admin]`), then only `assistant`/tool entries that the test appends (the `--start` call, the merge call that the later default-branch push reads: `_session_admin_merges` gate:1868, `_own_start_since` gate:2758-2771). "Zero owner prompts" is asserted as: no second human entry is written, and every gate call returns no `block`.
- Reviewer stand-in: the real `SubagentStop` hook `subagent_stop_reviewer_done.py`, fed a constructed sub-agent transcript whose first three lines are the reviewer prefix, `Task ID:` and `Commit:` (`World.reviewer`, lines 194-203). The record is hook-written and chain-anchored, so the gate's own check runs for real.
- Verify stand-in: a stub `claude` on `PATH` that prints the JSON result with one `**Verdict:**` line (`World.answer`, lines 148-158); the real verify hook does the run, the record, the row and the close-out.
- Test-run stand-in: the real `post_tool_trace.py` with one `Bash` pytest event (`World.test_run`, lines 185-192).
- Steps: (1) reviewer + `verified()` on the ticket; (2) `main` gets a commit that conflicts in `app.py` and adds a board row; (3) gate call for `git merge main` with `cwd` = the own worktree: allowed (new); the test then runs the real `git merge main`, gets the conflict, runs the board resolver (item 6), writes the resolved `app.py`, commits; (4) gate call for `git merge feat/t951` from main: **refused** (stale reviewer record and no pass for the new commit: `NO_REVIEWER`, `NO_PASS`); (5) reviewer + `--start` on the new commit; (6) gate call for the merge: allowed; the test runs the real merge and asserts that `main` holds both sides and that the merge was a fast-forward or clean; (7) with a local bare `origin`, the gate call for `git push origin main`.
- Negative runs, same chain: stub answers `FAIL` (refused at 6); step 5 without the reviewer (refused); step 5 without `--start` (refused); no `post_tool_trace` test run (refused: `trace_shows_verification` gate:371-378); conflict markers left in `app.py` (refused, new check in item 5).
- **Red run first**: the whole test fails today at step 3 (E1 text). Record that output as the BEFORE.

**What it can prove headless.** Every hook decision on the chain, with real git, real hook processes, real hook-written records. That no step needs a second typed request.
**What it cannot prove.** The real `claude -p "/verify"` judgement (stub). A real fresh-context Reviewer's judgement (constructed transcript). That the Supervisor model follows the steps without asking (doctrine, not a hook). Claude Code's own permission prompts and the auto-mode classifier. A network remote (`ls-remote` against a local bare repo only). Usage limits. The untested git < 2.38 `read-tree` path for a default-branch push.

**Files.** `tests/test_t415_full_automation.py` (new; imports `World` from the T410 test). **Pins moved**: none.

---

## Item 1 — AC 1: a test-only change gets a real verdict

**Current behaviour.** `vr.test_only_change` (vr:322-337) lists the changed test paths when every changed file is a test path or docs-only. `verify_request` (verify hook:440-452) then names the run commands (`vr.test_run_commands` vr:123-140) and says "SKIP is not an answer for them". The verdict still comes from the model's one `**Verdict:**` line (`parse` verify hook:417-437). A SKIP answer goes to `settle_skip` (verify hook:486-493, called at 602-603), `vr.docs_only_change` is None for a test path, and the row is written `☐ blocked` with "SKIP, and git does not show a change of docs-only files" (verify hook:127).

**Already done?** Mostly, by T403 (`test_t403_test_only_verify.py`, 19 tests). Left: a SKIP answer on a test-only branch is `blocked`, which is the case item 1 names.

**Ways.**
- **1-A (recommended): the hook runs the tests itself, only when the branch is test-only and the answer is SKIP.** In `run()`: `skip` + non-empty `vr.test_only_change(checkout, head)` → run each `vr.test_run_commands` command (argv list, no shell, `cwd=checkout`, the run's timeout, output to the run log) → `pass` only when every exit code is 0, else `fail`. Write a distinct record verdict (`tests-pass`, with `base`, like `skip-pass` vr:31-35) so that `vr.record_confirms_pass` (vr:340-360) repeats the path check before the gate trusts it, as T289 does. Risk: the model's SKIP is never read as a pass; the pass comes from exit codes of the changed tests. A test-only change that deletes tests passes when the rest of the dir passes: the same as a model PASS today. The hook executes repo test code: the headless run would execute the same commands. **Keeps**: fail on any non-zero exit; `blocked` for every other non-verdict; the gate's own trace check (gate:371-378).
- **1-B: the hook always runs the tests for a test-only branch and never calls `claude`.** No budget, no usage-limit `blocked`. Risk: the `/verify` judgement of the Acceptance Criteria is lost for the whole class, not only for SKIP. WEAKER in spirit (verify becomes "tests exit 0"). Not recommended.
- **1-C: ask the model a second time on SKIP.** Costs a second budget; still not deterministic. Not recommended.

**Test and red run.** `.claude/hooks/tests/test_t415_verify_run.py`: test-only branch, stub answers SKIP, a passing test file → row `☑ pass`, record `tests-pass`; same with a failing test → `☑ fail`; a branch with one runtime file + SKIP → still `blocked`; gate refuses a `tests-pass` record whose range holds a runtime file. Red today: the first two cases give `☐ blocked`.

**Files.** verify hook, `vr`, tracks (`### Auto verify (Stop hook)`), new test.
**Pins moved.** `test_t403_test_only_verify.py:142` `test_ac3_a_skip_on_a_test_only_branch_stays_blocked` (the owner's rule A of 2026-11-30: "a SKIP on it is `blocked`, never a pass"). Item 1 (owner, 2026-12-12) replaces "blocked" by "the hook runs the tests"; the SKIP itself is still never a pass. Say this in the test's docstring. Also `test_auto_verify_skip_pass.py` (record verdict list, if it pins `VERDICTS`), `tests/test_tracks.py` text pins.

---

## Item 2 — AC 2: the gate finds the record of a ticket that ran in its worktree

**Current behaviour.** Records are filed under the main checkout's slug from either side: `vr.record_root` (vr:150-153), `vr.record_path` (vr:156-159). Traces count from the main checkout and the ticket's own worktree: `am.evidence_roots` (am:544-553), `trace_dirs` (gate:362-368). The Evidence row is read in every live worktree (`evidence_search_dirs` gate:478-497) and on the merged branch (`committed_verify_row` gate:819).

**Already done?** **Yes, by T410.** Checked here: `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t410_own_worktree_evidence.py -k "ac4 or ac8 or ac7_a_whole"` → `17 passed, 77 deselected`. `test_ac4_the_gate_finds_the_record_whoever_started_the_run` (line 369) is AC 2's pass side; `test_ac8_a_fail_or_blocked_run_counts_for_nothing` (602) and `test_ac8_a_record_for_another_task_commit_or_session_is_refused` (620) are its refusal side.

**Ways.** 2-A (recommended): no code; one named test pair in `.claude/hooks/tests/test_t415_gate_scope.py` that re-asserts AC 2 from the main checkout (found → allowed; record deleted → refused). No red run exists (it is green on `ad29b8cb`); say so in the Evidence row. 2-B: nothing at all and cite T410: cheaper, but AC 2 says "each gets a test".
**What is left of the old problem** is not AC 2: it is the two-board gap of finding 2, handled in item 3 / E3.
**Files.** the new test only. **Pins moved**: none.

---

## Item 3 — AC 3 and E2: the gate judges only the ticket being merged

**Current behaviour.**
- In Progress: every In Progress row blocks unless T250 clears it. `session_owned_in_progress` (gate:1532-1563) keeps a task when the merge brings its branch (1547), when **this session worked on it** (`session_work.worked_on`, 1547-1548), or when `branch_carries_task_work` cannot rule it out (1550). A session that runs two tickets worked on both, so ticket B's row blocks ticket A's merge: "Tasks still In Progress: T414" (gate:4233-4234), E2.
- The session loop already frees the other tickets it holds, unless the command carries their commits: `LOOP_BOUND` (gate:2661-2662, set at 3018-3019, used at 4209-4219). It is set **only for the loop binding**, not for a task bound by name, by a new guide or by a short yes (gate:2978-2979).
- Ready for Review: the loop at gate:4236-4297 is board-wide. Any other Ready for Review ticket with no pass ("missing Stage 5 verify evidence", 4284-4288) or a ticked `fail` companion row (4280, 4293-4297) blocks A's merge, unless `LOOP_BOUND` filtered it or the command is a narrowed push (gate:4199-4204).
- Failed score (T400, gate:3669-3726) and parked (T380, gate:3453-3520) are already scoped to what the ref brings in; they are not the E2 cause.

**Already done?** Partly: for the loop binding (T348) and for a narrowed push (T197). Not for a named `[admin]` merge, and not across two boards.

**Ways.**
- **3-A (recommended): under any `[admin]` binding of task A, another ticket's row blocks only when the command carries that ticket's commits.** `admin_refusal` sets the bound task and refs for the named, guide and short-yes bindings too (the same tuple as `LOOP_BOUND`, with "others" = every other In Progress or Ready for Review row). `_gate` then drops row B from `in_progress` and `ready_review` only when `branch_carries_task_work(...)` is False for B (gate:1494-1523: True on any doubt: no branch known, a missing ref, a git error). A's own row keeps every check: In Progress blocks, the pass must be the hook's and committed (gate:3035-3038), rule A (gate:4291), the reviewer record (gate:4300). **Keeps**: every refusal for A; every refusal for B's code when the merge brings it. Risk: B's unverified commits on a branch that neither B's row nor B's worktree names are not seen; this limit exists today for the loop (T348) and T250. The cap of 3 stays where it is (loop binding only).
- **3-B: the same for every merge of one task branch, with or without a tag (replace T250's "this session worked on it" by "the merge carries its commits").** Fully matches the words of item 3. **WEAKER** for an untagged session: T250's rule (owner-approved 2026-11-04) goes. Moves `test_t250_session_ownership.py:391` and `:400`. Not recommended; put on the cut list.
- **3-C: no code; tell the Supervisor to use the session tag so that the loop binding frees the others.** Does not fix E2 when the owner names the task, and does not fix finding 2.

**E3 belongs here (the binding).** Recommended with 3-A: the loop binding reads A's row from the board of A's own worktree too (`am.own_worktree`, am:518-541; the same roots as `am.evidence_roots`). The proof stays the hook's: the close-out note's session and commit, the run record written at or after this session's own start, the pass, and the branch holding the commit (`_closed_out_since` gate:2743-2753). Risk: the worktree's board is a file the model can write; so is the main one. No refusal is dropped: without the own start, the record or the pass, nothing binds. The other reading of E3 (a per-request `[admin]` that names no task should bind what the session verified) changes the owner's T284/T323 rule: not recommended, owner question Q3.

**Test and red run.** `.claude/hooks/tests/test_t415_gate_scope.py`, built with the T410 `World` and the `test_merge_gate_t210.py` fixtures:
1. A verified and reviewed, B In Progress and worked on by this session, `merge A [admin]` → allowed. Red today: "Tasks still In Progress: T952".
2. The same with B in Ready for Review and a `☑ fail` verify row → allowed. Red today: "missing Stage 5 verify evidence".
3. A's branch cut from B's branch → refused. 4. A's own verify row `fail` / no reviewer record / no test run in the trace → refused (three tests).
5. Session tag `[admin]`, session rooted in main, run started from the own worktree, row closed out on the worktree's board, no task named → allowed. Red today: the E3 text.
6. The same with no own `--start` in the session → refused.

**Files.** gate; `merge_gate_guard.py` + `test_merge_gate_guard.py` (T415 in `AUTHORISED_TASKS`); tracks (`### Admin tag` item 3, `### Session tags`).
**Pins moved.** `test_merge_gate_guard.py:141-145` (the tuple). Possibly `test_admin_tag.py` and `test_t348_admin_parallel.py` cases that expect "Tasks still In Progress" for a named binding with a second held ticket: list them from the first red-to-green run. `test_t250_session_ownership.py` stays (untagged). `.claude/hooks/tests/data/t190_pre_change_gate_output.txt` and `t197_...txt` are untagged captures: stay.

---

## Item 4 — AC 4 and E4: a clean run, and a retry with one command

**Current behaviour.**
- The headless run's cwd is the task's checkout (verify hook:467). The hook does not look at what the run leaves there. A stray untracked `skills/verify/` then shadows the built-in `/verify` (`.claude/skills` is a symlink to `skills/`; there is no `skills/verify/` in the repo), the next run prints no verdict line, and `parse` answers `blocked` "no single verdict line" (verify hook:437). Where the folder came from is not proven; the likely source is the headless run itself.
- Retry: `--start` refuses while the result is filled for this code (`due` / `filled_for`, verify hook:178-203) or the log exists (exclusive create, verify hook:225-231). tracks:946-969 makes the Supervisor reset the row by hand, commit, delete the log, and start again (4 steps, T306).

**Already done?** No.

**Ways, clean run.**
- **4-A (recommended): the hook lists untracked files before and after the run and moves the new ones out.** Before `call_claude` and after it: `git status --porcelain -z --untracked-files=all` in the checkout. New untracked paths are moved to `.claude/verify-runs/<ID>-<sha12>.created/` in the main checkout (already ignored: `.gitignore:59`) and named in the run log. Nothing is deleted. Add a pre-flight: an untracked `skills/verify*` or `.claude/commands/verify*` at the start is moved the same way, so a stale one cannot break the run. Risk: a live session that creates a new untracked file in the same worktree during the run gets it moved (it is not lost; the log names it). **Keeps**: every verdict rule; the hook issues no writing git command.
- **4-B: run `claude -p` with the file tools switched off (`--disallowedTools`).** Stops the cause. Risk: a `/verify` that needs a scratch file is `blocked` more often; `Bash` can still create files. Use as a second layer only after a measurement.
- **4-C: run the verify in a throwaway `git worktree` of the commit.** Cleanest state. Risk: the hook would run a writing git command (verify hook:83-85 says it never does); folder trust for a new path; the trace files its test runs by worktree branch. Not recommended.
- **4-D: delete what the run created.** Meets AC 4 in the fewest lines. Risk: deletes a live session's new file: "discarding work" is an owner stop. Not recommended.

**Ways, retry.**
- **4-E (recommended): `stop_auto_verify.py --retry <ID>`.** It starts a new run only when the current result is the hook's own `☐ blocked` row for the same code (`vr.AUTO_ROW_TAG` in Notes, no `☑`, `vr.same_code` with the head). The lock is a second exclusive log named by the blocked commit, `<ID>-<blocked sha12>.retry.log`, so there is exactly one retry per code, with or without a commit of the blocked row in between. No row reset, no commit, no log delete. The run carries the start stamp (T372), so the loop binding sees it (`_stamped_start_since` gate:2774-2802). **Keeps**: only the hook writes a pass; a `fail` is never retried (it needs a fix round and a new commit); a row the user filled is never started over; a third run is impossible.
- **4-F: `--start` retries by itself when it finds its own `blocked` row.** One command fewer to learn. Risk: the Stop-hook backstop shares `due()` and would then re-run every blocked task at every stop (budget). Needs a separate path for `--start` only; more pins move (`test_auto_verify.py`, `test_t206_start_usage.py`). Not recommended.
- **4-G: keep T306's hand steps and script them outside the hook.** The script would edit the row: a second writer of the result. Not recommended.

**Test and red run.** `.claude/hooks/tests/test_t415_verify_run.py`: (1) stub `claude` creates `skills/verify/SKILL.md` and `junk.txt` → after the run `git status --porcelain` shows only the report file (and the board, when closed out); both paths are under `.created/`. Red today: both listed as `??`. (2) a pre-existing untracked `skills/verify/` → the run still reads a verdict. (3) blocked run, then `--retry` → a second run, row rewritten, exit 0; a second `--retry` → exit 1, nothing started; `--retry` on a `fail` row, on a user row, on a `pass` row → exit 1. Red today: `--retry` is a usage path that starts nothing (verify hook:633-640).

**Files.** verify hook; tracks:946-969 (the 4 hand steps become one command) and its pointers; `templates/` lines that name the retry.
**Pins moved.** `tests/test_t306_admin_retry_blocked.py` (pins the wording of the 4 steps: `test_ac1_to_ac6...`, `test_ac1_once_is_said_once_and_the_steps_are_numbered`, the mutation controls, `test_ac7_templates...`, `test_ac8_pointers_agree`); `test_t206_start_usage.py` (usage text, if `--retry` gets the same arity rule); `tests/test_tracks.py`.

---

## Item 5 — AC 5 and E1: a ticket merges the default branch into its own branch

**Current behaviour.** Finding 3. Under a tag the merge must name one task branch (gate:2908-2912, 2959-2961). Without a tag every In Progress row blocks (gate:1537-1539). T401 already made the parked check and rule A treat default-branch commits as nobody's work (`held = default`, gate:3473-3477; `heads = head + default`, gate:3896-3900), and `review_blockers` has no target for a source that names no task (gate:3259-3262), so the two tag-independent checks that follow already pass.

**Already done?** No. T401 did the parked side only (`test_t401_main_into_branch.py`).

**Ways.**
- **5-A (recommended): one new allowed shape, "update merge", read before the two refusals above.** All of these must hold, else the command is judged exactly as today:
  1. the command is one git action, `git merge [--no-edit|--no-ff|--ff-only] <S>`, one source;
  2. `<S>` is the local default branch (`_main_branch()` gate:1728, `refs/heads/<name>` resolves) or the one integration branch named by a new setting (Q2);
  3. the branch checked out at the command's directory names exactly one task T (`_ref_task_id` gate:1198), is not the default branch, and that directory is T's own worktree (`am.own_worktree`) or the main checkout with T's branch checked out;
  4. T is this session's ticket: named in the `[admin]` request, or its guide was added after it, or this session worked on T (`session_work.worked_on`);
  5. under a tag, `_admin_repo_refusal` (hooks, config allowlist, attributes), the one-git-command rule and the `-c` rule still apply (gate:2854-2893).
  Then: `admin_refusal` returns None without the pass requirement (there is nothing to publish), and `_gate` does not count T's own In Progress row or other tickets' rows for this command (default-branch commits are not theirs). Nothing reaches the default branch. The merge makes a new commit on T's branch, so T's old pass (`vr.same_code` vr:403-425) and old reviewer record (gate:3101-3102, `_reviewed_code_is_tip` gate:3183) no longer cover the tip: **the later merge of T is refused until a fresh reviewer and a fresh auto verify pass exist for the merge result.** That is the "re-run the checks" of the Requirement. **Keeps**: every refusal for unreviewed, unverified or untested code; `git merge <other task branch>` into T's branch, `git merge main` in another ticket's worktree, `git pull`, an octopus merge: all as today.
- **5-B: also accept the old reviewer record when the update merge had no conflict** (tree equals `git merge-tree`). Saves one reviewer spawn and one verify run per update. **WEAKER**: code that was never reviewed together would merge on a record for other code (T341 says "ran on the exact code being merged"). Not recommended.
- **5-C: no gate change; update by `git switch -C <new> main` + cherry-pick (the T389 way, `tasks/TASK_REVIEW_T389.md:39`).** No refusal moves. Risk: not "merge", loses the branch history, and is exactly the hand work E1 lists. Not recommended.

**Conflicts left in (AC 5's second half, guide Edge Case 3).** The update merge stops on a conflict; the resolution is committed with `git commit`, which this gate does not read (`BLOCKED_PATTERNS` gate:140-151 are merge, push, pull, rebase). So add one refusal, at the point every path crosses: **for each task branch a merge or default-branch push brings in, refuse when `git diff --check <default>...<tip>` reports "leftover conflict marker"** (only those lines; whitespace errors are ignored). It only adds a refusal. Also judge `git merge --continue` the same way under a tag (today "an `[admin]` merge names exactly one task branch" refuses it; keep that, and document `git commit` as the way to conclude). Risk: a test fixture that holds real marker lines would be refused; allow none at first and see what the differential run shows.

**Test and red run.** `test_t415_gate_scope.py`: `git merge main` in T951's own worktree, session tag `[admin]`, T951 In Progress and worked on → allowed (red today: E1 text); untagged → allowed (red today: "Tasks still In Progress: T951"); the same command in T952's worktree by a session that never worked on T952 → refused; `git merge feat/t952` into T951's branch → refused; `git merge main feat/t952` → refused; after the update merge, `git merge feat/t951` from main → refused with the reviewer and pass lines until both are renewed; a tip with `<<<<<<<`/`>>>>>>>` lines → refused; a repo with an executable `pre-merge-commit` hook → refused under the tag.

**Files.** gate; tracks (`### Admin tag` item 2, `### Session tags` step 4 and the parking list: "a merge conflict" on the update merge is no longer a parking reason by itself); optionally `.claude/settings.json` `"env"` for Q2.
**Pins moved.** `test_admin_tag.py:356` (`MERGE + " main"` in the task worktree is refused: stays refused only if that session did not work on T900; check, else split the assert); `test_t250_session_ownership.py:417` (`git merge --no-ff main` keeps every blocker: it runs in the project root, not in a task worktree, so it should stay; check); `test_merge_gate_t210.py:391`, `test_merge_gate_push_scope.py:323-324` (chained with a push: stay refused by the one-action rule); `test_merge_gate_t211.py:276-277` and `test_t389_merged_ref.py:157` (already allowed: stay); `test_gate_hidden_verbs.py` (pins "names exactly one task branch").

---

## Item 6 — AC 6 and E6: the board and `memory/learnings.md` merge with both sides kept

**Current behaviour.** No `.gitattributes`. Local board mode (no `.claude/board.json`), so `PROJECT_KANBAN.md` is tracked and every ticket branch carries its own copy; the close-out edits the copy of the worktree it was started from (T410). `scripts/board_sync.py` handles only the online cache (`pull` 251, `push` 351, `push_status_local` 417); it has no merge code. Conflicts come from: two branches adding rows at the same place, the `**Last updated**` line, and a row that one side moved and the other side's neighbours changed. E6 itself names two other files: the `AUTHORISED_TASKS` tuple (`merge_gate_guard.py`) and its full-tuple pin (`test_merge_gate_guard.py:141-145`), plus `test_ac6` (`tests/test_t356_middle_track.py:127-135`).

**Already done?** No.

**Ways.**
- **6-A: `.gitattributes` with `merge=union` for the two files.** Meets AC 6 and Success Criterion 4 word for word. Two problems. (1) Finding 1: it trips the T295 refusal for every `[admin]` merge and push, so it needs an exemption in `_sets_a_driver` (exactly `merge=union`, exact paths, root `.gitattributes` only). That narrows a documented refusal: **WEAKER** by the letter of the hard rule, though `union` is built in and a repo-config `merge.union.driver` is already refused by the config allowlist (tracks:887-896). Owner only (Q1). (2) Union keeps both sides of a conflicting hunk line by line: a row that one side moved (In Progress → Done) and the other side kept ends up in two sections, and a ticket shown In Progress and Done blocks the next merge or, worse, reads as Ready for Review after Done. Guide Edge Case 4 cannot be met by union alone; a duplicate check must follow every merge. On git < 2.38 the `[admin]` default-branch push refuses any file changed on both sides (tracks:911-913).
- **6-B (recommended): no attribute; a resolver the Supervisor runs when the merge stops, `scripts/merge_keep_both.py`.** For `PROJECT_KANBAN.md`: a three-way merge by task ID from the index stages (`git show :1:` / `:2:` / `:3:`): a row only one side changed, added or moved takes that side; a row both sides changed differently stays a conflict (exit 1, file untouched); `**Last updated**` takes the later date; a task ID in two sections after the merge is an error. For `memory/learnings.md` (append-only bullets under fixed headings): `git merge-file --union` on the three stages, then drop exact duplicate lines. It runs `git add` for a file only when it resolved it fully. No `merge=` line, no config key: the T295 refusals are untouched, and the gate needs no change. Risk: the merge still stops once (the Supervisor runs one command, the owner is not asked); a bug in the resolver could drop a row, so the test must compare row sets. Deviation from the letter of AC 6 ("a merge driver or attribute") and of Success Criterion 4 ("no conflict"): the guide needs that wording changed, or Q1 answered for 6-A.
- **6-C: a custom merge driver (`merge.board.driver` in repo config + attribute).** Row-aware and automatic. Trips two T295 refusals (the config allowlist and the attribute line), and a driver is a program the merge runs. **WEAKER**. Not recommended.
- **6-D: stop the conflict at the source: ticket branches never edit the board; only the main checkout's board changes.** Reverses T410's D1 (the close-out writes the board it was started from). Out of scope.

**E6's own files (the allowlist tuple and its pins).** Not covered by item 6's two files. Ways: (i) leave them; the Supervisor resolves by hand, it is a two-line conflict (recommended for T415: cut list); (ii) one file per authorised task in a folder, so two tickets never touch the same line. (ii) changes an audit mechanism that the owner signs ("Adding a task is the record", `merge_gate_guard.py`): owner question Q4, later ticket.

**Test and red run.** `tests/test_t415_keep_both.py`: scratch repo; branch X adds a row under In Progress and a learnings bullet; branch Y adds another row at the same place, moves a third row to Done and adds a bullet under the same heading; `git merge` stops; the resolver exits 0; the board holds every row once, in the right section; learnings holds both bullets once; no marker lines. A row changed on both sides → exit 1 and the conflict stays. Red today: there is no resolver (or, for 6-A, `git merge` exits 1 with a conflict).

**Files.** `scripts/merge_keep_both.py` (new, outside `.claude/hooks/`: ordinary code, no leave needed), its test, tracks (`### Session tags`: what to run when the update merge stops), `memory/learnings.md` pointer. For 6-A instead: `.gitattributes`, gate (`_sets_a_driver`), `test_admin_repo_allowlist.py:324`, `test_t317_session_tags.py`, `test_admin_tag.py`, tracks:898-900 and 1042-1043.
**Pins moved.** 6-B: none. 6-A: the four listed.

---

## E3 — "T413 is not the task of the `[admin]` request"

Handled in item 3 (the binding reads the own worktree's board). Open fact for the Supervisor, from the T413 session's own transcript: which tag form was in force (session tag or per-request), on which board T413's row stood, and which checkout the gate ran from. If the session tag was on and the row was closed out on the worktree's board, finding 2 is the cause and slice A fixes it. If it was a per-request `[admin]` that named another task, the refusal is the owner's rule working as written (T284, T323) and the fix is doctrine: run the flow under the session tag. Q3 only if the owner wants more.

## E5 — Debates from an earlier session had to be run again

**Current behaviour.** The Stop check counts Advocate calls from three places: `memory/event-trace/<ID>.jsonl` (no time limit), `_untagged.jsonl` (only the last `CLAUDE_AUTO_CHECK_WINDOW_S`, default 6 h: Stop check:140, 155-160, 222-246), and this session's transcript after a `resolve-question` Skill call with `task=<ID>` (Stop check:294-343). The Advocate prompt carries no task ID (`skills/resolve-question/references/advocate.md:6`), so its trace record lands in `_untagged.jsonl` and expires after 6 h. T293 adds: a Debate counts only from the task's first change **in this session** (Stop check:605-611, `DEBATE_BEFORE_WINDOW` 513), in the trace and in the transcript.
Two cases: (a) the same session, more than 6 h later, Debate run without the `task=` Skill argument (T414: `tasks/TASK_REVIEW_T414.md:90`); (b) a later session (T389: `tasks/TASK_REVIEW_T389.md:13`): T293 drops the earlier session's Debate by design.

**Already done?** No.

**Ways.**
- **E5-A (recommended, case a): file the Advocate call under its task when it is made.** The trace hook already files a spawn whose prompt carries `Task ID: <ID>`; add that line to the Advocate and Scanner templates after their fixed first line (the first line is what `is_advocate_call` reads, Stop check:259). The record then sits in `<ID>.jsonl`, which has no 6 h limit. T293's rule is untouched. Risk: none to a check; the Advocate learns the task ID (it could already read the repo). Files: `skills/resolve-question/references/advocate.md` and `scanner.md` (outside `.claude/hooks/`), a test that the trace files it.
- **E5-B (case b): count a hook-filed Advocate record of the task from an earlier session**, when it is dated at or after the task's first recorded work in any session (the earliest record in `<ID>.jsonl`). **WEAKER** than T293 as written (the owner's T291-T293 window): a Debate no longer has to follow this session's first change. Owner only (Q6).
- **E5-C: raise `CLAUDE_AUTO_CHECK_WINDOW_S`.** Fixes case a only, for every untagged record at once. WEAKER (a blunt window). Not recommended.
- **E5-D: no change; a resumed ticket re-runs its Debates.** Costs 2-3 agent calls per `DEBATED` line per resume. This is today.

**Test and red run.** `test_t415_debate_evidence.py`: an Advocate spawn with the new template line, dated 7 h ago, in the same session → counted (red today: "fewer Advocate calls"); without the line → not counted (as today); T293's before-the-window case → still not counted.
**Pins moved.** E5-A: `test_stop_attribution_t287.py`, `test_debate_window.py` only if they pin the template's exact lines; `test_skill_spec_conformance.py` / `test_skill_reference_pointers.py` if they pin `advocate.md`. E5-B: `test_debate_window.py`, `test_t324_test_run_not_work.py`.

---

## AC 8 — the differential run

Extract the old hooks with `git archive ad29b8cb .claude/hooks` into a temp folder (the whole folder: the gate imports `lib/`). For a table of (board state, session, command) events, run both gates as processes on the same scratch repo and compare `decision`. The table: every command string of the existing gate suites (`MERGE`, `PUSH`, `PULL` cases of `test_merge_gate_t210.py`, `test_admin_tag.py`, `test_t250_session_ownership.py`, `test_t348_*.py`, `test_t389_merged_ref.py`, `test_t410_*.py`), built with their own fixtures. Assert: the set "old = block, new = allow" equals exactly the named new shapes (update merge into the own branch; a bound merge with another ticket's row; the two-board loop binding), and for none of them was the old reason one of: no pass, uncommitted row, rule A, no reviewer record, no test run, failed row of the merged task, parked, failed score. T389's reviewer did this by hand over about 315 events (`tasks/TASK_REVIEW_T389.md:63-65`). Limit: it covers the events the suites build, not all commands.

## AC 9 — a person is still asked

Finding 6. Provable by test: force push refused under `[admin]` (`test_admin_tag.py` `test_sc7_...`, stays); `pre_tool_sensitive_path.py` unchanged (assert no T415 commit touches it and its suite passes); the update merge refuses `--abort`-style control flags as today. Provable only as a doctrine pin: `git reset --hard`, `git branch -D`, `git clean -f`, deploy, incident close (`### Stops that stay`, tracks:684-700; `release-plan` plans only). T415 must add no `permissions.allow` rule. Q5.

---

## Slice order

| # | Slice | AC | Depends on | Files |
|---|-------|----|-----------|-------|
| A | Gate scope: other tickets' rows (3-A) and the two-board loop binding (E3) | 3, 2 (test only), 8 | — | gate, guard allowlist, tracks, `test_t415_gate_scope.py` |
| B | Update merge into the own branch (5-A) + the conflict-marker refusal | 5, 8 | A (same file, same fixtures) | gate, tracks, same test file |
| C | Verify run: moved-out files (4-A), `--retry` (4-E), test-only SKIP (1-A) | 4, 1 | — | verify hook, `vr`, tracks, templates, `test_t415_verify_run.py` |
| D | Keep-both resolver (6-B) | 6 | — | `scripts/merge_keep_both.py`, `tests/test_t415_keep_both.py`, tracks |
| E | Debate evidence (E5-A) | — (E5) | — | two skill reference files, one test |
| F | End to end + differential + AC 9 pins + the final tracks text | 7, 8, 9, 10 | A, B, C, D merged | `tests/test_t415_full_automation.py` |

Vital slice, as the guide says: A and B (E1, E2, E3), then F. C, D and E each remove one hand step.

## One ticket or sub-tickets

**Split.** One context cannot hold it: the gate is 4,314 lines and High risk, A and B change its allow path (T389, a smaller change to the same file, took 9 review rounds), C is a second hook with its own pins, D and E are separate code. Each needs its own reviewer and auto verify pass, and A+B, C, D, E touch disjoint files, so three can run at once under the cap.

- **T415a — the gate judges the ticket being merged** (slices A + B; C3, High; gate only). Holds AC 3, AC 5, AC 2's test, and the differential harness of AC 8.
- **T415b — the auto verify run cleans up, retries with one command, and settles a test-only SKIP** (slice C; C2, High because it is a hook). AC 1, AC 4.
- **T415c — keep-both merge for the board and learnings** (slice D; C2, Medium). AC 6.
- **T415d — Debate evidence is filed under its task** (slice E; C1, Low). E5.
- **T415 (parent)** — slice F after a, b, c are in `upgrading`: AC 7, AC 8's final run, AC 9, AC 10, tracks.

ID note: the owner's leave is by ID. `tests/test_t356_middle_track.py:135` pins the allowed tasks for hook files as exactly `["T413", "T414", "T415"]`, and both checks match a whole word (`\bT415\b`), so a commit subject "T415a" does **not** match and a new ID (T422…) is not covered. Either every sub-ticket commit names `T415` as a whole word (for example `fix(T415): a — …`) and the sub-tickets are board rows `T415` slices, or the owner extends the leave to new IDs (Q7). T421 is taken (Backlog); the next free IDs are T422-T425.

## What needs the owner

- **Q1 (item 6).** AC 6 says "a merge driver or attribute". Any `merge=` attribute is refused by the T295 rule for every `[admin]` merge and push, and a blind union can duplicate a moved board row. Recommended: accept a resolver script that the Supervisor runs when the merge stops (no attribute, no refusal changed), and reword AC 6 and Success Criterion 4. Alternative: exempt exactly `merge=union` on the two paths in the T295 check (narrows a refusal you documented).
- **Q2 (item 5).** "The shared integration branch" has no setting today; only `EASY_KIT_DEFAULT_BRANCH` exists (am:200-214) and it is unset. Recommended: the update merge accepts the default branch only; for the T413-T415 work add `EASY_KIT_INTEGRATION_BRANCH=upgrading` to `.claude/settings.json` `"env"` (inside your leave). Alternative: default branch only, and `upgrading` stays a hand merge.
- **Q3 (E3).** Only if the T413 refusal came from a per-request `[admin]` that did not name T413: keep "a per-request `[admin]` binds only the task it names" (recommended; the session tag is the hands-off form), or let it bind any ticket the session itself verified after the request.
- **Q4 (E6).** The conflicts you saw were in `AUTHORISED_TASKS` and its pin, which you sign. Recommended: leave them in T415 (a two-line hand resolve by the Supervisor, no prompt to you). Alternative: a later ticket moves the list to one file per task.
- **Q5 (AC 9).** No hook in this repo asks before `git reset --hard`, `git branch -D` or `git clean -f`. Recommended: AC 9 is proven for force push and secrets by test and for these three by a doctrine pin; T415 adds no allow rule. Alternative: wire the `git-guardrails-claude-code` hook (a new check and a settings change).
- **Q6 (E5).** Recommended: only file the Advocate call under its task (no rule changed); a ticket resumed in a new session still re-runs its Debates (T293). Alternative: count an earlier session's hook-filed Debate for the same task (changes T293).
- **Q7 (split).** Recommended: sub-tickets commit under the whole word `T415` so your "Allow for T413-T415" covers them. Alternative: new IDs T422-T425 and you extend the leave.
- **Item 1 moves your rule A of 2026-11-30** ("a SKIP on a test-only branch is `blocked`"): after 1-A the hook runs the tests instead. Item 1 of 2026-12-12 asks for exactly this; no question, but the pin test changes and the report must say so.
- **Not asked, stays yours by existing rules:** `git pull` and any fetch from a remote (gate:2956-2958; "Never push this repo"), every push of this repo, a conflict in a row that both sides changed.

## Cut list (not built in T415)

3-B (untagged sessions keep T250's rule) · 5-B (old review reused after a clean update merge) · 4-B/4-C (tool limits or a throwaway worktree for the run) · 6-A/6-C unless Q1 says so · E5-B unless Q6 says so · the allowlist as one file per task (Q4) · `git pull` under `[admin]` · any change to the default-branch push shape (tracks:904-915).

## Assumptions

- The stray `skills/verify/` came from a headless run. Not proven; 4-A removes the effect either way.
- E3's cause is finding 2. Not reproduced; test 5 of item 3 is written first and decides.
- `git merge-tree --write-tree` and a real `git merge` give the same tree for a clean merge with no attribute (true without 6-A; with 6-A it must be tested).
- Line numbers are at `9d3d3a77`; the gate file changes often.
