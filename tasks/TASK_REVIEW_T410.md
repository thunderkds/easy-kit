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
Checks: tests: the guide's command `443 passed` (before the round 1 fix) and the full suites at `3f193c66` `5 failed, 9665 passed, 7 skipped` (the five are explained in Evidence); reviews: `code-review` and `security-review` by the Supervisor, no P0 to P2; `Reviewer: T410` round 1 FAIL at `46435cda` (one P1, fixed), round 2 PASS at `02b7b28b` (no P0 to P2, four P3; its run of the guide's command: `554 passed in 136.33s (0:02:16)`); real run: none on this repository (refused, see below), the end-to-end tests run the real hooks as their own processes (auto-checked, not /verify)
Memory: `memory/decisions.md` "T410: evidence of a ticket counts from two checkouts", its line in `memory/MEMORY.md`, a note in the T203 entry of `memory/decisions.md`, and the merge-gate learning in `memory/learnings.md` corrected
Not done: merge (signed off by the owner on 2026-12-03; the brain does it locally after its checks); push (yours); auto verify: ☑ pass (session f84f3f3b-e349-4a1d-b18e-edc48a4e9ecc, commit 49fc39d647e3bce41efd6a06a57d6ce8d0382f3c, log .claude/verify-runs/T410-49fc39d647e3.log)
Paused: done not moved — Gate 5: no test run in memory/event-trace/T410.jsonl

## Owner's sign-off (AC 11)

Signed off on 2026-12-03, on code commit `3f193c66` (`3f193c668a710046b6a25eda40a408222e5c768a`). The owner's exact words, typed in the brain chat and passed on to this session by the brain:

> T410: I sign off on 3f193c66, merge it

Before that, the brain showed the owner the open points: the sometimes-failing test (it fails perhaps slightly more often with T410), and that an agent could write a false "tests ran" line by hand, today already and with T410 in one more place.

## What was refused during the work

- A throwaway probe script (an inline heredoc with git commands): `[hook:pre_bash] Auto-mode gate — cannot push/merge: • cannot tell: the command may run git push, merge or pull in a hidden form …`. Not run in any form, as the owner ordered.
- A real run in this worktree of `stop_auto_verify.py --start T410` and `--start T389` (both expected to refuse) with a print of `evidence_roots`: refused by the Claude Code auto mode classifier, "[Destructive or Unwanted Actions]". Not run in another form. The real behaviour is shown by the end-to-end tests only.
- The auto verify start from the main checkout, as the guide orders for this ticket, 2026-12-03: `T410: not at Ready for Review on PROJECT_KANBAN.md — nothing started`. The row is at Ready for Review on this branch, and in Todo on the main checkout's board. Not tried in another form.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t410_own_worktree_evidence.py` (AC 1-10, T1-T3, the edge cases). With the four older files of the guide's command: `443 passed in 271.68s (0:04:31)`, 2026-12-03 |
| Verification command run | ☑ pass | the guide's command, run on the code of this commit before one comment in `stop_auto_verify.py` was rewrapped: `443 passed in 271.68s (0:04:31)` |
| Negative cases hold | ☑ pass | first run of the new file before any hook change: `57 failed, 29 passed`; the three messages of the requirement came from the real hooks. AC 8 cases: `test_ac8_*`, `test_ac2_*`, `test_t1_*` |
| verify | ☑ pass | auto-run by hook, session f84f3f3b-e349-4a1d-b18e-edc48a4e9ecc, commit 49fc39d647e3bce41efd6a06a57d6ce8d0382f3c, log .claude/verify-runs/T410-49fc39d647e3.log — pass; done not moved: Gate 5: no test run in memory/event-trace/T410.jsonl |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `main...HEAD`: 5 hook files and their readers. `scripts/lane_check.py`: `lane: C3, 12 files, 1146 lines, FITS; unpredicted: tasks/TASK_GUIDE_T410.md, tests/test_auto_verify.py` (at `c736d1a5`; the second file is in the guide's pin-test row) |
| Full smoke suite still green (no regression) | ☑ pass | at `3f193c66`, in this worktree, 2026-12-03: `5 failed, 9665 passed, 7 skipped, 679 subtests passed in 857.63s (0:14:17)`. Not fully green; none of the five is shown to come from T410: two fail on `main` too, two fail on every branch that edits a hook, one is the sometimes-failing test below, which fails on `main` too (the rates are under "Open point" and in the answers to round 2) |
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

## Stage 4 review, round 2 (fresh-context reviewer, commit 02b7b28b)

**Verdict: PASS.** No P0, P1 or P2 finding. The round 1 P1 is fixed (the Verification Command now includes `tests/test_hooks_from_plugin.py` and is green). Four new P3 notes, none blocks the merge. AC 11 (the owner's sign-off on the exact code commit) stays open, as the guide says. This PASS is for `02b7b28b` only; any later code or test change makes it stale (guide line 9).

Startup reads: PROJECT_SPEC.md, tasks/TASK_GUIDE_T410.md, agents/qa.md, skills/code-review/SKILL.md, skills/code-review/references/security-reviewer.md (also tasks/TASK_REVIEW_T410.md, read only after the code, and the whole diff `main...02b7b28b`, 17 files). The `Skill` tool is not in this reviewer's tool list, so both checklists were applied by hand: code-review (correctness, testing, maintainability, standards, security, adversarial, over-engineering) and security-review (`security-reviewer.md`: boundary, three outcomes, hooks and installer section). No implementing sub-agent ran (the Supervisor wrote the code), so the startup-reads check of `code-review` has nothing to compare. Entry point `stop_auto_verify.py --start` is in the diff (reachable). `memory_search` was not used (the memory slice and the guide were enough).

### Acceptance Criteria (checked against the code and the tests at 02b7b28b)

| # | Result | Code | Test that shows it |
|---|--------|------|--------------------|
| 1 | met | `stop_auto_verify.py` `own_start` (265-278), `start_one` (339-395), `start` (217-245) | `test_ac1_start_in_the_own_worktree_starts_one_run_on_its_head`, `test_ac1_start_with_no_project_variable_finds_the_worktree_from_the_cwd` |
| 2 | met | `own_start` refuses unless `own_worktree(main, id)` is `ROOT`; `stop_hook` keeps `linked_worktree` refusal (not edited) | `test_ac2_another_tasks_worktree_starts_nothing`, `_a_task_with_no_worktree_`, `_the_main_row_names_another_branch`, `_two_worktrees_name_the_task_...`, `_a_detached_head_`, `_the_stop_hook_in_the_own_worktree_starts_nothing`; narrowed `tests/test_auto_verify.py::test_t203_p2_the_hook_in_a_linked_worktree_starts_nothing[stop,start]` |
| 3 | met | one `O_EXCL` log under the main checkout (`start(..., root=main)`) | `test_ac3_one_task_and_commit_is_run_once_from_both_checkouts` |
| 4 | met | `verify_record.record_root`, `record_path`, `write_record` (main slug only); readers in the gate use `read_record(ROOT, ...)` which now resolves the main slug | `test_ac4_the_gate_finds_the_record_whoever_started_the_run`, `test_ac4_records_are_written_under_the_main_checkouts_slug_only` |
| 5 | met | `pre_bash_block_unsafe_merge.py` `trace_dirs` (362), `trace_shows_verification` (371); `auto_closeout.evidence_gaps` calls the same function | `test_ac5_the_close_out_counts_a_test_run_in_either_trace`, `test_ac5_the_gates_ready_for_review_check_counts_either_trace` |
| 6 | met | `_reviewed_commits(path, task_id, root)` reads anchors of the checkout that wrote the file; `trace_shows_review` loops `trace_dirs` | `test_ac6_the_gate_finds_the_reviewer_in_either_trace`, `test_ac6_the_anchors_are_those_of_the_checkout_that_wrote_the_trace` |
| 7 | met | `auto_closeout.close_out(board_root=...)`, `verify_record._only_closed_out`, `same_code` (403-424) | `test_ac7_a_whole_ticket_from_its_own_worktree` (real hooks as processes: reviewer, run, close-out, commit, merge from both checkouts allowed), `test_ac7_the_row_moves_on_the_board_the_run_was_started_from` (2 sides), `test_ac7_a_row_in_another_lane_is_never_moved`, `test_ac7_a_worktree_that_left_the_branch_during_the_run_gets_no_move`, `test_ac9_a_main_row_the_user_moved_during_the_run_is_left_alone_on_both_boards` |
| 8 | met | `auto_mode.own_worktree` (trusted row branch, else the one worktree naming the task; same common git dir; HEAD on that branch); `evidence_roots` | `test_ac8_no_test_run_in_either_trace_keeps_the_row`, `_evidence_of_any_other_worktree_does_not_count`, `_a_broken_chain_in_the_own_worktree_is_no_reviewer`, `_a_hand_written_line_...`, `_a_fail_or_blocked_run_counts_for_nothing`, `_a_record_for_another_task_commit_or_session_is_refused`, `test_roots_*` (9), `test_another_tasks_worktree_with_the_same_folder_name_gives_nothing` |
| 9 | met | `main_checkout`/`evidence_roots` return the hook's own root on any git failure; `record_root` falls back to `root`; `linked_worktree` False on failure | `test_ac9_a_project_with_no_worktree_and_no_git_reads_its_own_root`, `test_ac9_when_git_fails_only_the_hooks_own_root_is_read`; the older suites in the command (554 passed) |
| 10 | met | `record_dir` untouched (resume mark keeps its own root); `pin_slug` only for the main root | `test_ac10_the_slug_of_each_checkout_is_unchanged`, `.claude/hooks/tests/test_t369_stable_slug.py` (green, unchanged) |
| 11 | open, as the guide says | the owner signs off on the exact commit; "None yet" above | not a reviewer's check |

Owner decisions. **D1**: `start_one` reads the worktree's own `KANBAN` only after `own_start` passed, and a row branch must equal `branch_of(ROOT)`; the Stop hook is not changed; `test_ac2_only_the_own_row_at_ready_for_review_counts`, `test_ac2_the_worktrees_own_row_names_another_branch`, `test_ac2_a_worktree_with_no_board_file_starts_nothing`. **T1**: `same_code` + `_only_closed_out` + the `_raw_diff` allowlist (report and board only, regular files, no rename, no mode doubt); `test_t1_the_committed_moved_row_keeps_the_pass`, `_the_moved_row_alone_keeps_the_pass`, `_any_other_board_change_undoes_the_pass`, `_a_code_change_beside_the_moved_row_undoes_the_pass`, `_the_users_own_verify_line_gains_nothing` (`closed_out=False` in `user_line_confirmed`). **T2**: `own_start` returns `<main>/.claude/hooks/stop_auto_verify.py` or a refusal; `test_t2_the_run_uses_the_main_checkouts_copy`, `test_t2_no_copy_in_the_main_checkout_starts_nothing`. **T3**: `merge_gate_guard.py` and `test_merge_gate_guard.py` list T410 (the only edits to those two files); `test_t3_the_gate_allowlist_names_t410`.

### The gate question (what does the gate, the auto verify start or the close-out accept now that it refused before?)

Everything newly accepted, and the guide line that allows it:
1. A trace in the task's own worktree counts for the test run and for `ReviewerDone` (AC 5, 6). The reviewer lines stay chained and anchored under that checkout's own slug. Other worktrees, another repository and a worktree not on the named branch give nothing (own probe, 11 cases: `OK` for all; a `GIT_DIR` in the environment does not redirect; two rows with two branches give none).
2. A run record is read from the main slug by a hook whose root is any linked worktree (AC 4). A decoy worktree session can therefore read a genuine record of the main slug, but every reader still checks task, commit, session, the record's `pass`, that the branch holds the commit, and for `[admin]`/`[ticket]` the session's own `--start` call and a record written after it. A second session in the main checkout had the same reach before. No new pass can be made this way. Rejected as a finding.
3. `same_code` now also accepts a committed board change (AC 7, T1). My own probe (11 cases, scratch repository): the close-out's move alone is True; a note for another commit, another row edited, a new row elsewhere, an unticked row, the row not first in Done, a copy left in Ready for Review, a junk `Last updated` line, and a code file beside the move are all False. Only the row text is free (N2 below).
4. `--start` from the own worktree starts a run (D1). The run is `claude -p` under the budget cap, the verdict is the model's, and the close-out revalidates `own_worktree == board_root == checkout_of(report)` before it moves a row.

I found no path that makes the merge gate, the auto verify start or the close-out accept a pass without the run record the agent cannot write, with another task's, a decoy's or another repository's evidence, or with a code change after the verified commit.

### Round 1 findings, state at 02b7b28b

| # | Round 1 | State | Reason |
|---|---------|-------|--------|
| 1 | P1 `__file__` lines | **fixed** | `grep -n __file__ stop_auto_verify.py`: lines 100 (`sys.path.insert`) and 238 (`subprocess.Popen`), both forms the plugin test allows; `tests/test_hooks_from_plugin.py` is in the command and passes |
| 2 | P2 non-own worktree loses its own trace | **stays, sound** | AC 8 asks for it; the guide's Brainstorming "The Stop check" now says so; fail-closed |
| 3 | P3 log path in the row | **fixed (text)** | the guide's checklist line and `tracks.md` say the path in the row is relative to the main checkout; `--start` prints an absolute path |
| 4 | P3 `needs_validation` hand-written trace in a decoy named by the T203 rule | **open, stays `needs_validation`** | I did not read `.claude/settings.json` (not mine to touch); the Supervisor names it for the owner |
| 5 | P3 two pickers | stays, sound | fail-closed; the cost is a paused close-out |
| 6 | P3 one `try` for both roots | stays, sound | fail-closed, availability only; changing it makes the gate accept what it refuses today |
| 7 | P3 third parser, up to 3 `git` per `record_path` | stays, sound | cost only; see my timing under the flaky test |

### New findings

| # | Sev | Conf | File:line | Finding and concrete failure scenario |
|---|-----|------|-----------|--------------------------------------|
| N1 | P3 | 75 | `.claude/hooks/lib/verify_record.py:403` (`same_code(..., closed_out=True)`); callers that use the default: `stop_auto_verify.py:183`, `pre_bash_block_unsafe_merge.py:530`, `:812`, `verify_record.py:469` | The default is the wider rule; only the user's `/verify` path (`:778`) opts out. A future caller that forgets the argument gets the T1 allowance for a pass T1 does not cover (T1 is for the close-out's own note only). Safer shape: default `False`, opt in at the four sites. Hardening, not a defect today. |
| N2 | P3 | 75 | `.claude/hooks/lib/verify_record.py:378-399` (`_only_closed_out`) | The moved row is checked for its start (`- [x] `), its place (first under `### Done`) and its tail (the close-out's note for `verified`); the rest of the row is free, and the row need not have been in Ready for Review (or there) at the verified commit. Probe: after a genuine pass, a head whose row has `Risk: Low | Track: minimal` rewritten, or whose row is added from nowhere, keeps `same_code` True. Scenario: a commit on the task branch rewrites the Risk, Track or `Started … branch` text of the row in the same commit as the move; the pass counts, and after the merge `row_branch` and `Track: minimal` readers see the edited row. T1's words ("nothing differs except this ticket's row") allow it, and no pass is created, so this is hardening: the close-out changes exactly two things (`- [ ]` to `- [x]`, and the appended ` | note`), so `new_row == old_row` with those two changes is a cheap exact check. |
| N3 | P3 | 75 | `.claude/hooks/stop_auto_verify.py:265-278` (`own_start`, answer T2) | Version skew, read from the code and not run. The worktree's copy of the hook starts the run, but the main checkout's copy does it. If the main copy is older than T410 (main on an older branch, or before this task is merged), it ignores `CLAUDE_AUTO_VERIFY_BOARD` and its older gate reads only main's trace: the close-out moves the main board's row if that row is in Ready for Review there, else pauses with "Gate 5: no test run". Fail-safe (no pass the gate refuses), but surprising. One line in `tracks.md` would settle it. |
| N4 | P3 | 75 | `stop_auto_verify.py:253` (`am._plain_git`, a private name used across modules); `verify_record.py:368-375` (`_board_lines` repeats `_git` for bytes); `docs/claude-md/tracks.md:482-495` (the own-worktree rule is stated twice, the new paragraph and the older "The worktree is the one whose branch the task's board row names") | Maintainability and a doc repeat. Not wrong. |

Other personas: standards (names, comments in the file's style, `[ticket]` commit tags, allowlist comment block) no finding; testing (52 new test functions, red first as recorded in Evidence, negative cases in the same file) no finding; over-engineering: the helper set (`_plain_git`, `_git_dirs`, `_listed_worktrees`, `main_checkout`, `own_worktree`, `evidence_roots`) has several callers each and is the vital slice the guide names; the cut list is respected (no copy of trace files, no new store, no slug change). Stale-reference sweep: `PROJECT_SPEC.md` glossary, `tracks.md` and the guide are updated; the remaining "starts nothing" hits (`tracks.md:560`, old task files, `tasks/MINIMAL_LOG.md`) are still true or history.

### Security review (by hand), leads and verdicts

- Hand-written Done row plus the close-out's note keeps a pass with no run: **rejected**. The record of the hook (task, commit, session, verdict) is still required (`_auto_row_confirmed_at`), and the diff may touch only the report and the board. Round 1 probe C showed it (`same_code` True, merge still refused with no record); I did not repeat it.
- Forged `CLAUDE_AUTO_VERIFY_BOARD`: **rejected**. `start()` pops it and sets it only for a worktree start; `call_claude` drops it; `close_out` re-checks `own_worktree == board_root == checkout_of(tasks_dir)`.
- A worktree list that lies (removed folder, other repository, detached HEAD, left branch, two rows, `GIT_DIR` in the environment): **rejected**, probes OK.
- A session in a decoy worktree reads the main slug's record: **rejected** (above, item 2).
- Main's copy of the hook runs (T2): accepted by the owner; the executed file is the main checkout's tracked copy, with fixed argv, no shell. A forged `--run` call by an agent is not new (it needs the same `claude -p` run).
- A refused `--start` still counts as the session's "own start" in `_own_start_since`: not new (it did before T410); with T410 the sessions that can combine it with a record are the ones in linked worktrees too. `needs_validation` none; the loop conditions (row in Ready for Review on that session's board, committed row on the branch, `held` commit) still bind.
- Round 1 lead 4 (hand-written trace in a decoy named by the T203 rule): `needs_validation`, unchanged. Missing fact: whether `.claude/settings.json` denies agent writes to `memory/event-trace/**` in a worktree. Safe check: read that deny list.

### The sometimes-failing test: my answer (settled from the code and runs before I read the "Open point" section)

`tests/test_auto_verify.py::test_t203_ac3_off_still_runs_a_marked_task[start]`, `[Errno 17] File exists` in `_project()`.

Cause, caught in the act:
1. The shell of this user sets `PYTEST_ADDOPTS=-o tmp_path_retention_policy=failed` (`~/.zshrc:180`; it shows twice in the environment, because the line appends on every shell start). With that policy pytest runs `rmtree` on a test's folder as soon as the test passes.
2. `[stop]` passes as soon as the `verify` row is written (`_wait_row`). Its detached run (`start_new_session`) is still in the close-out, about 70 ms more.
3. pytest deletes `.../test_t203_ac3_off_still_runs_a0`. The next test `[start]` asks for a numbered folder: if the zombie has not yet re-made the old name, `[start]` gets `a0` again, the same path as `[stop]`; if it has, `[start]` gets `a1` and passes.
4. The zombie keeps writing into the path (`os.makedirs` for the close-out lock, `__pycache__` for modules it imports late, which makes `.claude/hooks/lib` again). `[start]`'s `_project()` then collides: `(project/".claude").mkdir(parents=True)` or `shutil.copytree` into `hooks/lib` raises `FileExistsError`. Both forms occurred. Proof: in the failing folders only `proj/.claude/hooks/lib/__pycache__/*.pyc` and `board/__pycache__` exist and the pytest folder holds `a0` and the `current` link only; in the passing ones both `a0` and `a1` exist with the same stray directories; a trivial two-test file with the same option leaves an empty base folder.
5. With `PYTEST_ADDOPTS=` empty the failure did not occur in 30 runs (the T410 tree).

Does the diff cause it, or make it more likely? It does not cause it: the copy of `main` (`cec3cbac`, also the merge base) fails the same way, 4 of 60 and 2 of 60 in two batches. T410 adds about 5 to 6 `git` processes to the run's tail (`main_checkout` in `record_root` and `trace_dirs`, `own_worktree`: 3 `git` each time): I measured the time from the `verify` row to the exit of the run, 15 runs per tree, two rounds, median 0.069 s and 0.071 s on the baseline against 0.075 s and 0.078 s on T410 (a 6 to 8 ms, about 10 percent, longer window). So it can make the failure slightly more likely, but my failure counts do not show how much: the batches that ran one after the other gave T410 27 of 289 and the baseline 6 of 250 (other sessions were loading the machine, load average 6 to 10), the one interleaved batch gave 0 of 100 for the baseline and 2 of 100 for T410. I cannot rule out a small increase; I do not call it a defect of the diff.

Compared with the "Open point" section: I agree on the cause in every step (the retention option, the same folder name for `[start]`, the test that ends when the row is written, the detached run still going on to the close-out and its late `__pycache__` writes). I disagree on two points. (a) "`main` loads the same modules at the same step": T410 does more in that tail (the extra `git` processes above), so the window is a little longer, not equal; the table's equal totals (5 of 280 each) are one controlled measurement, and mine point the same way only within noise. (b) The cache files are one of two ways the zombie makes the path again; the `os.makedirs` of the lock folder is the other, so `-B` or `PYTHONDONTWRITEBYTECODE` would not cure it. The cure is the one the section names: the test (or the shared `_project` fixture) must wait for the end of the run before it ends (the log shows the last close-out line, and no process has the project as its working folder). The failure is also specific to a machine with that option: the default policy `all` never deletes the folder.

### Commands run (tree clean at 02b7b28b; `CLAUDE_TRACE_ANCHOR_DIR` a temporary folder; probes in `/tmp/claude-1000/s/504876628071/scratchpad/`, outside the repository)

```
$ python3 scripts/lane_check.py tasks/TASK_GUIDE_T410.md main...02b7b28b0576f72a4284c0d2cfe28d556d259bf5
lane: C3, 12 files, 1212 lines, FITS; unpredicted: tasks/TASK_GUIDE_T410.md, tests/test_auto_verify.py

$ python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_t410_own_worktree_evidence.py tests/test_auto_verify.py .claude/hooks/tests/test_merge_gate_evidence.py .claude/hooks/tests/test_merge_gate_t210.py .claude/hooks/tests/test_t369_stable_slug.py tests/test_hooks_from_plugin.py -q -p no:cacheprovider
554 passed in 136.33s (0:02:16)

$ python3 -B -I probe_same.py     (same_code on 11 boards in a scratch git repository)
OK  x10 and "code change beside row: False (want False)"; N2 shown by "risk text rewritten in row (allowed by T1) True"

$ python3 -B -I probe_roots.py    (own_worktree / evidence_roots, 11 cases: real, decoy, row-less, missing branch, two worktrees, two rows, GIT_DIR, left branch, not a repo, symlink)
OK x11

$ python3 -B -m pytest tests/test_auto_verify.py::test_t203_ac3_off_still_runs_a_marked_task -q -p no:cacheprovider --basetemp=<tmp>   (repeated)
T410 tree, option as the shell sets it: 2/6, 0/8, 5/25, 2/30, 5/60, 11/60, 2/100 failed
copy of main/merge base cec3cbac, same option: 0/30, 4/60, 2/60; interleaved 0/100 against T410 2/100
T410 tree, PYTEST_ADDOPTS= (empty): 0/30
```

I ran no other suite (the guide's command once, the rest on request: other sessions share the machine). The 100-pair interleaved run was the heaviest thing I started; nothing is left running.

### Not checked

- `.claude/settings.json` deny rules (not read; lead 4 stays `needs_validation`).
- A real headless `claude -p` run; Windows and macOS path behaviour; a plugin install beyond `test_t2_*`; an online board (`board.json`) beyond the tests that give a worktree no board file.
- The full suites of the repository (the Supervisor's numbers above stand; I did not repeat them).
- N3 (version skew) and the exact time cost of the extra `git` calls in the gate hook path were read from the code or measured on the run's tail only, not on a live gate call.
- AC 11 (the owner's sign-off): not a reviewer's check.

### Supervisor's answers to round 2

- N1, N2, N4 (P3): left. They are hardening and tidiness; a code change now would need a new review and new suites. N2 is inside the wording of the owner's answer T1. All three are named for the owner at the sign-off.
- N3 (P3): left. It describes this ticket's own run too: the main checkout's copy of the hook is older than T410 until the merge, so the close-out may pause. The guide says so in its Test Plan.
- The sometimes-failing test: the reviewer is right that the two versions are not equal in the tail of the run. T410's is 6 to 8 ms longer (about 10 percent), because of its extra `git` processes. "`main` loads the same modules at the same step" above is true, and not the whole picture.
- All counts of failures, `main` against T410. Interleaved, so under the same conditions: 0 of 60 and 0 of 60; 0 of 60 and 0 of 60; 5 of 280 and 5 of 280; the reviewer's 0 of 100 and 2 of 100. Together 5 of 500 and 7 of 500. Not interleaved, under the load of other sessions: the reviewer's 6 of 250 and 27 of 289, and the Supervisor's 6 of 14 on T410 alone.
- The Supervisor's reading: the interleaved runs show no clear difference, so the code was not changed. The runs that were not interleaved look worse for T410, and they cannot be told apart from load. A slightly higher rate is possible. This stays open for the owner's sign-off. The cure is in the test: wait for the end of the run. The failure needs the pytest option that this computer sets.

### HTML report pages (Stage 4 step 6)

`reports/code-review_fix-t410-own-worktree-evidence_20261203T203322.html` and `reports/security-review_fix-t410-own-worktree-evidence_20261203T203322.html`, made 2026-12-03 from both review rounds. They are on disk in this worktree only and not committed: `.gitignore` keeps `reports/*` out ("local-only, never commit"), and a commit of them after `02b7b28b` would make the reviewer record stale (`pre_bash_block_unsafe_merge.py` `_review_free`).

The slot `auto verify: running (T182)` above is the text that the run replaces with its result. At the time of this commit no run had started: it is started from the main checkout, not by this session.
