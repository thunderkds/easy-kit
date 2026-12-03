# TASK_REVIEW — T410: Auto verify, the merge gate and the close-out work from a ticket's own linked worktree

> Sibling of `tasks/TASK_GUIDE_T410.md`.

---

## Auto decisions

Mode: auto
1. `--start` in the own worktree takes that worktree's board row for the one ticket as Ready for Review — RULE: `tasks/TASK_GUIDE_T410.md` § Approach (decision D1, option A, settled by the owner 2026-12-03)
2. the pass survives the committed row move, the main checkout's copy of the hook does the run, and T410 is on the gate's allowlist — RULE: `tasks/TASK_GUIDE_T410.md` § The owner's answers of 2026-12-03 (T1, T2, T3)
3. the close-out moves the row on the board the run was started from, and on no other — DEBATED: A, the board of the start (Advocate 1: A; Advocate 2: A; Advocate 3: A) ⚠ decided for you — please review
4. a plugin install and a worktree with no board file start nothing from the worktree — RULE: `tasks/TASK_GUIDE_T410.md` § The owner's answers of 2026-12-03 (T2: "If it is missing, nothing starts")
5. a pass of the user's own `/verify` still ends with any board change — RULE: `tasks/TASK_GUIDE_T410.md` § The owner's answers of 2026-12-03 (T1 covers the close-out's own note only)
6. no merge and no push — RULE: `tasks/TASK_GUIDE_T410.md` § Acceptance Criteria (AC 11) and the owner's request ("No merge, and push nothing")
Checks: tests: the guide's command `443 passed` (before the round 1 fix) and the full suites at `3f193c66` `5 failed, 9665 passed, 7 skipped` (the five are explained in Evidence); reviews: `code-review` and `security-review` by the Supervisor, no P0 to P2; `Reviewer: T410` round 1 FAIL at `46435cda` (one P1, fixed), round 2 OPEN; real run: none on this repository (refused, see below), the end-to-end tests run the real hooks as their own processes (auto-checked, not /verify)
Memory: `memory/decisions.md` "T410: evidence of a ticket counts from two checkouts", its line in `memory/MEMORY.md`, a note in the T203 entry of `memory/decisions.md`, and the merge-gate learning in `memory/learnings.md` corrected
Not done: merge (yours, after your sign-off on the exact code commit); push (yours); auto verify: not started yet

## Owner's sign-off (AC 11)

None yet. The owner signs off on the exact code commit before its merge.

## What was refused during the work

- A throwaway probe script (an inline heredoc with git commands): `[hook:pre_bash] Auto-mode gate — cannot push/merge: • cannot tell: the command may run git push, merge or pull in a hidden form …`. Not run in any form, as the owner ordered.
- A real run in this worktree of `stop_auto_verify.py --start T410` and `--start T389` (both expected to refuse) with a print of `evidence_roots`: refused by the Claude Code auto mode classifier, "[Destructive or Unwanted Actions]". Not run in another form. The real behaviour is shown by the end-to-end tests only.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t410_own_worktree_evidence.py` (AC 1-10, T1-T3, the edge cases). With the four older files of the guide's command: `443 passed in 271.68s (0:04:31)`, 2026-12-03 |
| Verification command run | ☑ pass | the guide's command, run on the code of this commit before one comment in `stop_auto_verify.py` was rewrapped: `443 passed in 271.68s (0:04:31)` |
| Negative cases hold | ☑ pass | first run of the new file before any hook change: `57 failed, 29 passed`; the three messages of the requirement came from the real hooks. AC 8 cases: `test_ac8_*`, `test_ac2_*`, `test_t1_*` |
| verify | ☐ pass / ☐ fail / ☐ N/A | |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `main...HEAD`: 5 hook files and their readers. `scripts/lane_check.py`: `lane: C3, 12 files, 1146 lines, FITS; unpredicted: tasks/TASK_GUIDE_T410.md, tests/test_auto_verify.py` (at `c736d1a5`; the second file is in the guide's pin-test row) |
| Full smoke suite still green (no regression) | ☑ pass | at `3f193c66`, in this worktree, 2026-12-03: `5 failed, 9665 passed, 7 skipped, 679 subtests passed in 857.63s (0:14:17)`. Not fully green; none of the five is shown to come from T410: two fail on `main` too, two fail on every branch that edits a hook, one is the sometimes-failing test below, which fails on `main` as often |
| **Companion score (easy-verifier)** | ☑ N/A | not run: the `score` skill is optional |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: a hook change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: a hook change |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: a hook change |

---

## Demonstration

**BEFORE**: the new test file on the hooks of `main`, 2026-12-03, before the first implementation commit: `57 failed, 29 passed`. The real hooks printed: "this checkout is a linked worktree; auto verify starts only from the main checkout's board"; "T951 has no passed auto verify committed on feat/t951"; "Gate 5: no test run in …/T951.jsonl".

**AFTER**: the same file passes in full; `test_ac7_a_whole_ticket_from_its_own_worktree` takes one ticket from Ready for Review to Done and to a merge the gate allows, with every step in the worktree.

**DELTA**: a ticket worked in its own linked worktree can be verified, closed out and merged without hand edits of the board, the trace or a record.

**WITNESS**: the Supervisor session of 2026-12-03; the reviewer's own run is under "Review" below.

## Supervisor's own review, 2026-12-03 (at `c736d1a5`)

`code-review` and `security-review` were applied by the Supervisor to `main...HEAD`, in the session that wrote the code, with no sub-tasks. No P0, P1 or P2 finding. Two checklist cases had no test (a worktree with no board file; two worktrees with one folder name): added. The independent view is the fresh reviewer's.

## Stage 4 review, round 1 (fresh-context reviewer, commit 46435cda)

**Verdict: FAIL** (one P1: the diff breaks an existing test, `tests/test_hooks_from_plugin.py::test_no_data_path_comes_from_file[stop_auto_verify.py]`; no P0; the gate-widening paths I tried were all closed).

Startup reads: PROJECT_SPEC.md, tasks/TASK_GUIDE_T410.md, agents/qa.md, skills/code-review/SKILL.md, skills/code-review/references/security-reviewer.md (also tasks/TASK_REVIEW_T410.md, the full diff `main...46435cda`). The `Skill` tool is not in this reviewer's tool list, so both checklists (code-review: correctness, testing, maintainability, standards, security, adversarial, over-engineering; security-review: the `security-reviewer.md` rules) were applied by hand. `memory_search` was not used (no memory slice given; the guide and the diff were enough).

### Acceptance Criteria (checked against the code and the tests at 46435cda)

| # | Result | Code | Test that shows it |
|---|--------|------|--------------------|
| 1 | met | `stop_auto_verify.py` `own_start` (265), `start_one` (343-392) | `test_ac1_start_in_the_own_worktree_starts_one_run_on_its_head`, `test_ac1_start_with_no_project_variable...` |
| 2 | met | `own_start` refuses unless `own_worktree == ROOT`; `stop_hook` still refuses in any linked worktree | `test_ac2_*` (9 cases), `test_ac2_the_stop_hook_in_the_own_worktree_starts_nothing`, the narrowed `tests/test_auto_verify.py::test_t203_p2_...` |
| 3 | met | one O_EXCL log under the main checkout (`start`, `root=main`) | `test_ac3_one_task_and_commit_is_run_once_from_both_checkouts` (4 orders) |
| 4 | met | `verify_record.record_root` / `record_path` / `write_record` always use the main slug | `test_ac4_the_gate_finds_the_record_whoever_started_the_run` (4), `test_ac4_records_are_written_under_the_main_checkouts_slug_only` |
| 5 | met | `pre_bash_block_unsafe_merge.py` `trace_dirs` (362) and `trace_shows_verification`; the close-out calls the same function | `test_ac5_*` (8 cases) |
| 6 | met | `_reviewed_commits(path, task_id, root)` reads anchors of the checkout that wrote the file; `trace_shows_review` (3183) | `test_ac6_*`, `test_ac8_a_broken_chain...`, `test_ac8_a_hand_written_line...` |
| 7 | met | `close_out(board_root=...)` (`auto_closeout.py`), `verify_record._only_closed_out` (378), `same_code` (403) | `test_ac7_a_whole_ticket_from_its_own_worktree` and 4 more `test_ac7_*` |
| 8 | met | `own_worktree` (auto_mode.py:518): branch of the main row, else the one worktree naming the task, same common git dir, HEAD on that branch | `test_ac8_*` (decoy, other task, detached, fail/blocked, wrong task/commit/session, broken chain, hand-written line), `test_roots_*` |
| 9 | met, with one change in behaviour (finding P2-1) | `evidence_roots` returns `[root]` when git fails | `test_ac9_*`; the old suites in the guide's command |
| 10 | met | `record_dir` untouched; `pin_slug` only for main | `test_ac10_the_slug_of_each_checkout_is_unchanged`, `test_t369_stable_slug.py` (green, unchanged) |
| 11 | open, as the guide says | the owner signs off on the exact commit; "None yet" above | not testable by a reviewer |

Owner decisions: **D1** (own worktree's row counts for `--start` only): `start_one` reads `KANBAN` of ROOT only when `own_start` passed, and the row branch must equal `branch_of(ROOT)`; tests `test_ac2_only_the_own_row_at_ready_for_review_counts`, `test_ac2_the_worktrees_own_row_names_another_branch`, `test_ac2_a_worktree_with_no_board_file_starts_nothing`. **T1** (committed moved row keeps the pass): `_only_closed_out` plus the `_raw_diff` allowlist (report and board only, regular files, no rename); tests `test_t1_*` (13 negative cases, the user's `/verify` line gains nothing). **T2** (main's copy of the hook does the run): `own_start` returns `main/.claude/hooks/stop_auto_verify.py` or a refusal; `test_t2_*`. **T3** (allowlist): `merge_gate_guard.py` and `test_merge_gate_guard.py` list T410; `test_t3_the_gate_allowlist_names_t410`.

### Findings

| # | Sev | Conf | File:line | Finding |
|---|-----|------|-----------|---------|
| 1 | **P1** | 100 | `.claude/hooks/stop_auto_verify.py:217` and `:346` | The diff adds two lines that hold `__file__` and are none of the three forms `tests/test_hooks_from_plugin.py:483-488` allows (`HOOKS_DIR = `, `sys.path.insert`, `subprocess.Popen`): `def start(task, head, started_by=None, root=ROOT, script=os.path.abspath(__file__)):` and `linked, main, script = linked_worktree(ROOT), ROOT, os.path.abspath(__file__)`. Failure scenario: run `python3 -m pytest tests/test_hooks_from_plugin.py` on this commit: `FAILED tests/test_hooks_from_plugin.py::test_no_data_path_comes_from_file[stop_auto_verify.py]`, `AssertionError: def start(...script=os.path.abspath(__file__)):`. On `main` the only two `__file__` lines are 95 and 228 (allowed). The guide's Verification Command does not include this file, so it stays green. Fix (not applied; not my file): build the hook path from the existing `HOOKS_DIR` constant (`os.path.join(HOOKS_DIR, "stop_auto_verify.py")`) or inside the `Popen` line, and re-run this test. |
| 2 | P2 | 75 | `.claude/hooks/lib/auto_mode.py:544-555` (`evidence_roots`), reached from `pre_bash_block_unsafe_merge.py:362` (`trace_dirs`) and `stop_auto_mode_check.py:438` (`traced_test_run`) | When a hook's root is a linked worktree that is **not** the task's own one by the trusted rule, its own trace no longer counts: `evidence_roots` returns only the main checkout (and the own worktree). Before T410 the hook's own root always counted. Probe A (worktree `work/misc`, main row names no branch, one other worktree names the task) and probe B (main row names `feat/renamed-away`, session root on `feat/t951`): `OLD True NEW False` for `trace_shows_verification`, old = hooks of `main`. Failure scenario: a Supervisor session in a worktree whose branch is not the one the main board row names runs the tests, then the Stop check (7) says "no test run" and blocks the stop, and the gate's Ready-for-Review check refuses. Fail-closed, so not a bypass; but the guide says the Stop check "needs no change: it checks the work of its own session, whose trace is in its own root", which is true only for the own worktree, and AC 9 names only "main checkout only" and "git fails". Decide: keep it (the tests `test_roots_from_another_worktree_leave_that_worktree_out` and the stray-root loop in `test_ac8_evidence_of_any_other_worktree_does_not_count` pin it on purpose; then say so in the guide) or add the hook's own root (that would break the stray-root assertions). |
| 3 | P3 | 75 | `.claude/hooks/stop_auto_verify.py:388-389`, run row written by `run()` | The `verify` row's Notes say `log .claude/verify-runs/T951-<12 hex>.log`, relative to the **main** checkout. From the own worktree that path does not exist (probe: `exists in own: False, exists in main: True`). Only the line `--start` prints is absolute. The guide's edge-case line 204 says "the log path in the row can be followed from both". Failure scenario: the user in the worktree opens the path in the row and finds nothing. |
| 4 | P3 | 50 | `auto_mode.py:518-541` (`own_worktree`), `pre_bash_block_unsafe_merge.py:371-396` | `needs_validation`. When the main board row names no branch and exactly one worktree's branch names the task, that worktree's `memory/event-trace/<ID>.jsonl` counts for the test-run check, and that check does not verify a hash chain (only `ReviewerDone` lines are chained and anchored). Probe (`test_probe_two.py::test_decoy_with_no_row_branch...`): real worktree on `chore/real-work`, decoy `fix/t951-decoy` with a hand-written trace line: `evidence_roots` = main + decoy, gate says `True`. This is the T203 "names the task" rule the guide adopts (AC 8 only refuses a decoy when the row names another branch), so I do not call it a defect. Missing fact: whether `.claude/settings.json` denies agent writes to `memory/event-trace/**` in a worktree as it does in the main checkout. Safe check: read that deny list. I could not: my `grep` of the file was refused (see "refused" below). |
| 5 | P3 | 75 | `auto_mode.py:518` against `auto_mode.py:432` (`find_for_task`) | Two worktree pickers with different rules. `find_for_task` counts only worktrees that hold the report; `own_worktree` counts every worktree whose branch names the task. With no branch on the main row and two worktrees naming the task (only one holds the report), `--start` from main starts the run in the report's worktree, but `own_worktree` is None, so its test run does not count and the close-out pauses with "Gate 5: no test run". Read from the code, not run. Fail-closed. |
| 6 | P3 | 75 | `pre_bash_block_unsafe_merge.py:3183-3196` | `trace_shows_review` has one `try` around the loop over both roots. An unreadable file or anchor in one root (for example a directory named `x.jsonl`, or a permission error) returns False for both, so a valid `ReviewerDone` in the other root is not found. Fail-closed, availability only. |
| 7 | P3 | 75 | `auto_mode.py:493-503` (`_listed_worktrees`); `verify_record.py:150-153` (`record_root`) | Maintainability: a third parser of `git worktree list --porcelain` beside `auto_mode.py:364`, `pre_bash_block_unsafe_merge.py:457` and `lib/task_context.py:639`. Cost: `record_path` now runs up to 3 `git` processes per call from a linked worktree, and `_pass_recorded_since` / `_stamped_start_since` call `read_record` once per record file in a loop. Not wrong; slower with many records. |

No finding from the other personas: standards (naming, comments in the file's style, `[ticket]` commit tags), testing (86 new cases, red first as recorded; the three requirement messages reproduced), correctness of `_only_closed_out`, `close_out` (the three-way `realpath` check) and `start()` (`BOARD_ENV` popped, then set only when `root != ROOT`).

### Security review (by hand), leads and verdicts

- Hand-written Done row plus the close-out's note keeps the pass without a close-out run: **rejected**. `same_code` still needs the hook's record for that task, commit and session (`auto_row_confirmed`, `_auto_row_confirmed_at`), the diff allows only the report and the board, and the gate accepted a merge with no row moved before this change. Probe C: `same_code` True, the merge still refused (`NO_PASS`) with no record.
- Forged `CLAUDE_AUTO_VERIFY_BOARD` makes a close-out move a row on the wrong board: **rejected**. `start()` pops it and sets it only for a worktree start; `close_out` re-checks `own_worktree == board_root == checkout_of(tasks_dir)`. Probe F: a `--start` from main with the variable set moves nothing on the worktree board.
- A worktree list that lies (removed folder, another repository, detached HEAD, newline path, same folder name): **rejected**. `own_worktree` needs the folder to be the top of a linked worktree of the same common git folder with `HEAD` on the named branch; probe H: the main checkout of another repository gets only itself.
- `GIT_*` redirects the new lookups: **rejected** for `_plain_git`. Hardening note: `verify_record._git` and the new `_board_lines` still pass `GIT_*` through, as `_git` did before.
- A session in a decoy worktree reads the run record from the main slug: **rejected**. The reader still needs the record's task, commit and session, and the session's own start stamp.
- Main's copy of the hook runs (T2): accepted by the owner; nothing starts when it is missing (`test_t2_no_copy_in_the_main_checkout_starts_nothing`).
- Lead 4 above: `needs_validation`.

### Commands run (all at 46435cda, tree clean, `CLAUDE_TRACE_ANCHOR_DIR` a temporary folder)

```
$ python3 scripts/lane_check.py tasks/TASK_GUIDE_T410.md main...46435cda
lane: C3, 12 files, 1210 lines, FITS; unpredicted: tasks/TASK_GUIDE_T410.md, tests/test_auto_verify.py

$ python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_t410_own_worktree_evidence.py tests/test_auto_verify.py .claude/hooks/tests/test_merge_gate_evidence.py .claude/hooks/tests/test_merge_gate_t210.py .claude/hooks/tests/test_t369_stable_slug.py -q -p no:cacheprovider
443 passed in 236.31s (0:03:56)

$ python3 -B -m pytest <15 files that name same_code, close_out, record_path, read_record, trace_shows_review, linked_worktree ...> -q -x
1 failed, 780 passed in 141.02s    (the P1 above; -x stopped it)
$ python3 -B -m pytest tests/test_hooks_from_plugin.py tests/test_t341_gate1_doctrine.py .claude/hooks/tests/test_t206_start_usage.py .claude/hooks/tests/test_t250_session_ownership.py tests/test_cleanup_task.py tests/test_self_review.py .claude/hooks/tests/test_merge_gate_push_scope.py -q
FAILED tests/test_hooks_from_plugin.py::test_no_data_path_comes_from_file[stop_auto_verify.py]
1 failed, 464 passed in 147.60s
$ python3 -B -m pytest tests/test_auto_mode.py tests/test_t307_admin_end_to_end.py tests/test_t306_admin_retry_blocked.py tests/test_t356_middle_track.py tests/test_claude_md_slim.py tests/test_agents_md_primary.py tests/test_memory_slice.py tests/test_auto_verify_shell_suites_t368.py tests/test_docs_t151.py tests/test_t343_direction_stop.py .claude/hooks/tests/test_t317_fix_round.py .claude/hooks/tests/test_agent_guide_dedup.py .claude/hooks/tests/test_t380_parked_ticket.py .claude/hooks/tests/test_memory_hook_note_truthfulness.py tests/test_site_changelog.py -q
2 failed, 496 passed in 39.91s
  FAILED tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change
  FAILED .claude/hooks/tests/test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]
```

The two failures in the last run are not caused by this diff as such: the first compares the branch's hook files with the merge base on purpose and is true for every hook branch (it is empty after a merge); `AGENTS.md` is byte-identical to `main` (`git diff --stat main -- AGENTS.md` is empty), so the second fails on `main` too. Not checked on `main` itself (the main checkout is off limits).

Probes (scratch folder outside the repository, files `test_probe_review.py` and `test_probe_two.py`, using the test file's `World`): A and B (finding 2) as above; C (hand-written Done row, no record): `same_code` True, merge refused; D (the board at the verified commit has no row for the task, head adds the Done row with the note): `same_code` True, harmless, the row is still the only change; E (`--start` from the own worktree while the main row is already Done): starts a run, the documented limit of D1; F as above; G (a trailing space after the note): refused; H as above. `8 passed` and `2 passed`.

Refused: `grep -n "event-trace\|harness-anchors\|verify-runs" .claude/settings.json` returned `Permission to use Bash with command grep -n "event-trace\|harness-anchors\|verify-runs" .claude/settings.json has been denied.` I did not run it in another form.

### Not checked

- The rest of the repository's roughly 240 test files (the "full smoke suite" row stays OPEN for the Supervisor); only the guide's command and the files that name the changed functions ran.
- `.claude/settings.json` deny rules (the read was refused), so finding 4 stays `needs_validation`.
- A real headless `claude -p` run: every run here used the tests' stub.
- Windows and macOS path behaviour; a plugin install (no main copy of the hook) beyond `test_t2_*`; an online board (`board.json`) beyond the tests that give a worktree no board file.
- AC 11, the owner's sign-off: not a reviewer's check, and "None yet" is correct at this commit.
- After a fix of finding 1 the reviewer record is stale: a code change needs a new fresh reviewer and a new owner sign-off (guide line 9).

### Supervisor's answers to round 1

- Finding 1 (P1): fixed. `start()` takes `script=None` and names its own file inside the `Popen` line. `tests/test_hooks_from_plugin.py` is now in the guide's Verification Command.
- Finding 2 (P2): kept, because AC 8 asks for it; written in the guide under "The Stop check".
- Finding 3 (P3): the guide's checklist line now says what is true: the path in the row is relative to the main checkout.
- Finding 4 (P3, needs validation): the T203 rule for a main row that names no branch, which the guide's "own worktree" definition adopts. Not changed; named for the owner at the sign-off.
- Findings 5, 6, 7 (P3): left. 5 and 6 fail closed, and to change 6 would make the gate accept something it refuses today, which is the owner's choice. 7 is cost and one more parser.

### Full suites at `46435cda` (scratch copy, 2026-12-03)

`34 failed, 9636 passed, 7 skipped, 679 subtests passed in 1918.72s (0:31:58)`. The run had `CLAUDE_PROJECT_DIR` set by the Supervisor, which sandbox tests do not expect. The same 34 tests without it, in this worktree with finding 1 fixed: `4 failed, 30 passed in 3.38s`. Of the four, two fail on `main` at `cec3cbac` too (run in the scratch copy: `2 failed, 229 passed`): `test_agent_guide_dedup.py::test_ac5_ac10_…[AGENTS.md-ea6ed03e]` and `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`. Two compare the hook files with `main`, so they fail on every branch that edits a hook, and passed on `main` in that run: `test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` and `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main`.

### Full suites at `3f193c66` (this worktree, 2026-12-03)

`5 failed, 9665 passed, 7 skipped, 679 subtests passed in 857.63s (0:14:17)`. Four are the ones named under `46435cda` above. The fifth is `tests/test_auto_verify.py::test_t203_ac3_off_still_runs_a_marked_task[start]`.

### Open point: a known sometimes-failing test (for the reviewer and the owner's sign-off)

`tests/test_auto_verify.py::test_t203_ac3_off_still_runs_a_marked_task[start]` fails now and then, while the fixture copies the hooks folder: `[Errno 17] File exists: …/proj/.claude/hooks/lib`. The test was not changed in T410.

Every run of the two cases `[stop]` and `[start]` together, 2026-12-03 ("busy" is the number of extra busy processes on 8 cores):

| Run | `main` (`cec3cbac`) failed | T410 (`3f193c66`) failed |
|-----|------|------|
| by hand, right after the full suites | not run | 6 of 14 |
| interleaved, busy 0 | 0 of 60 | 0 of 60 |
| interleaved, busy 24 | 0 of 60 | 0 of 60 |
| sweep, busy 0 | 3 of 40 | 3 of 40 |
| sweep, busy 2 | 2 of 40 | 0 of 40 |
| sweep, busy 4 | 0 of 40 | 1 of 40 |
| sweep, busy 6 | 0 of 40 | 0 of 40 |
| sweep, busy 8 | 0 of 40 | 0 of 40 |
| sweep, busy 10 | 0 of 40 | 1 of 40 |
| sweep, busy 14 | 0 of 40 | 0 of 40 |
| sweep, total | 5 of 280 | 5 of 280 |

In every comparison of the two versions the totals are equal. The 6 of 14 has no run on `main` beside it, so it says nothing about a difference.

Likely cause, read from the code and not caught in the act: the shell sets `PYTEST_ADDOPTS=-o tmp_path_retention_policy=failed`, so pytest deletes the folder of `[stop]` when it passes, and `[start]` gets the same folder name. The test ends as soon as the `verify` row is written, while the detached run still goes on to the close-out. There it loads the merge gate and its modules, and Python writes their cache files, which makes `.claude/hooks/lib` again in the reused folder. `main` loads the same modules at the same step. Not fixed here: a follow-up can let the test wait for the end of the run.
