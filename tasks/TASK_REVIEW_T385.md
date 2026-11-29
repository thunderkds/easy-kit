# TASK_REVIEW — T385: A full test run on `main` fails the same tests as a run by file

> Sibling of `tasks/TASK_GUIDE_T385.md`.

---

## Auto decisions

Mode: auto
1. T385 picked after T379 was parked: first ready ticket by priority and board order; one live session claims T319, T163 and T378 only, another claims none — RULE: `docs/claude-md/tracks.md` § Session tags
2. The guard fails the offending test (and puts the directory back) instead of restoring in silence — RULE: `tasks/TASK_GUIDE_T385.md` § Acceptance Criteria (AC 2, "a new test fails if it does not")
3. Round 1's P2 findings (a wider-scope fixture or `setup_module` can still leave the directory changed; `.claude/hooks/tests` has no guard) and P3 findings 5 and 6 are not fixed: the offender and AC 1-4 do not need them — RULE: `skills/code-review/SKILL.md` § Phase 4 — Apply Safe Fixes ("Present P2/P3 fixes as suggestions only.")
Resumed: 2026-11-29 — the user typed `/verify T385` in session b69d4b89
Checks: tests — see Evidence; reviews — `Reviewer: T385` round 1 FAIL on `c3e1fee2` (2 P1: AC 3 and AC 4 not recorded; code clean), recorded below; round 2 on `70a8e83c` FAIL (1 P1: one recorded cause was wrong), corrected; round 3 on `b72c8eda` PASS (P2 and P3 on the records, both fixed); security-review — built-in skill took the wrong range, and its exclusion 11 covers this test-only diff: no finding; real run — the full suite itself (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A hook that changes directory, run inside a test, breaks the tests after it"
Not done: merge (admin: after the auto verify pass); auto verify: ☐ blocked (session cff743f6-90b4-49b1-bb57-51af8abd785b, commit 5ac16bcbc26aa41ae77c2e517cd9af23b2f3c898, log .claude/verify-runs/T385-5ac16bcbc26a.log); push (`origin` is far behind and `EASY_KIT_ADMIN_REMOTE` is not set); guard gaps of round 1 (suggestions); 13 tests that also fail alone (below)

## Result against the Acceptance Criteria

AC 1 — the test: `tests/test_agent_ws_no_proc_t353.py::test_hook_create_without_proc_makes_the_worktree_and_prints_its_path`. A probe plugin that checked the working directory after each test stopped there: `... left cwd <deleted>` (run: `12 failed, 6143 passed` up to that point). It calls `agent_ws.cmd_hook_create` in-process, and `read_event` does `os.chdir` into the test's temp folder.

AC 3 — full run on `c3e1fee2`: `13 failed, 8490 passed, 5 skipped, 390 subtests passed in 532.43s`. The six files holding those 13, run alone on the same commit: `13 failed, 115 passed in 3.46s`, the same 13 IDs. Before, unchanged `main` `0e231a32`: `99 failed, 8323 passed`. `main` moved between the two (T380, T163).

AC 4 — each test that still fails, also alone:

| Test | Cause | Waits for |
|------|-------|-----------|
| `test_memory_channel_and_budget.py`: `test_live_memory_md_is_within_budget_today`, `test_ac10_growth_in_chars_without_growth_in_lines_turns_the_gate_red`, `test_ac11_many_short_lines_past_200_stay_green_while_under_budget`, `test_ac3_per_entry_report_is_advisory_and_never_fails` | `memory/MEMORY.md` is 46,057 characters, over the 42,000 hot-tier budget | a human-run `compact-memory` pass |
| `test_token_audit_format.py::test_memory_md_hot_tier_stays_within_char_budget` | the same budget | the same pass |
| `test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` | its pinned tuple lacks newer gate tasks (first extra item `T346`) | an update of the pin by a task that holds the gate files |
| `test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs` | 2 texts of the old page are no longer on `docs.html` | a `site/` edit (the unmerged T379 branch edits `docs.html`) |
| `test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load` | section `repository-layout` shows 157 words | the same |
| `test_bugfix_evidence_parity.py`: `test_sc1_properly_filled_bugfix_verify_row_is_not_blocked`, `test_sc2_blank_verify_notes_is_blocked`, `test_sc3_pass_in_result_column_only_is_blocked`, `test_sc4_old_three_row_bugfix_guide_is_still_blocked`, `test_ac7_gate_finds_verify_row_in_real_skeleton_shaped_guide` | the gate answers `Parked-ticket gate — cannot push/merge ... while T379 is parked (T380)`: the test sandbox does not replace `worktree_tasks_dirs()`, so the gate reads the real parked report in `../wt-t379`. Reviewer round 2: with it patched to return `[]`, `5 passed`; without, `5 failed`. They pass on `0e231a32`, which predates the parked gate | T379 no longer parked, or the test isolating that function (T386) |

Also seen by the reviewer: `test_auto_verify_skip_pass.py::test_ac3_one_path_outside_the_list_and_a_skip_answer_stays_blocked` fails now and then: 2 of 6 reviewer invocations had failures, one at `c3e1fee2` and one on a clone of `main` (T386).

---

## Reviewer findings

Reviewer: qa-expert, fresh context, 2026-11-27. Commit `c3e1fee2a5467384936eafc8a99dc233f6d590a3`, diff `main...c3e1fee2` (`main` = `99251646`). Code review and security review.

**Verdict: FAIL.** The code change has no P0 or P1. AC 3 and AC 4 are not met by what the commit records.

`lane: C2, 3 files, 53 lines, FITS; unpredicted: tests/conftest.py, tests/test_agent_ws_no_proc_t353.py, tests/test_cwd_guard_t385.py` (the guide predicts these files in words, not by path). Entry point: `Standalone — N/A`.

### P0
None.

### P1

| # | File | Finding | Conf. | Action |
|---|------|---------|-------|--------|
| 1 | `tasks/TASK_REVIEW_T385.md`, Demonstration (`**AFTER**: 2026-11-27, full run on `c3e1fee2`: `13 failed, 8490 passed, 5 skipped, 390 subtests passed in 532.43s`.`) | AC 3 has no evidence. No full run of the branch is recorded, and the edge case "More than one polluter" is open. A second polluter of the directory, environment or `sys.modules` would still fail later tests. | 100 | Run the guide's command on the branch. Compare failed IDs with a by-file run. Paste both. |
| 2 | `tasks/TASK_REVIEW_T385.md` (whole file); `PROJECT_KANBAN.md:100` | AC 4 is not delivered. No file lists each test that fails alone with its cause and what it waits for. The board row names three groups for "8" tests, with no test IDs. AC 1 also has no recorded evidence (reproduced below). | 100 | Add the list and the AC 1 proof to this file. |

### P2

| # | File | Finding and failure case | Conf. | Action |
|---|------|--------------------------|-------|--------|
| 3 | `tests/conftest.py:12-22` | The guard can be passed. `before` is read after wider-scope setup, and the check ends before wider-scope teardown. Six probes left the directory changed with no guard error, and the next module's test then failed: (A) module fixture that does `os.chdir` with no restore; (B) `setup_module`; (C) `teardown_module`; (D) module fixture teardown; (E) `setUpClass`; (F) `os.chdir` at import. No test in the repo does this with `chdir` today. | 100 | Add a second autouse guard with `scope="module"` and the same body. A probe of it caught A to E. F needs a check after collection (not probed). |
| 4 | `tests/conftest.py` (scope); `.claude/hooks/tests/conftest.py` | The 98 files in `.claude/hooks/tests` have no guard, and the guide's command runs them first. Probe: a test there did `chdir` + `rmtree` and passed. The next test in `tests/` then errored with `FileNotFoundError` at the guard's `os.getcwd()` (line 14), which blames the victim and restores nothing, so each later `tests/` test would error too. `.claude/hooks/tests/test_agent_ws_t345.py:755` already loads `agent_ws` in-process, the module whose `os.chdir` (`scripts/agent_ws.py:633`) caused this bug. | 100 | Put the guard where both directories get it (a root `conftest.py`, or the same fixture in the hooks conftest). |

### P3

| # | File | Finding | Conf. | Action |
|---|------|---------|-------|--------|
| 5 | `tests/conftest.py:12-22` | One healthy pattern fails: a module fixture that changes directory, restores at its teardown, and is first requested by `request.getfixturevalue` inside a test. The guard errors that test and moves back, so a sibling test that needs the fixture's directory fails. `git grep` finds no `getfixturevalue` in either test directory. | 100 | Accept, or state it in the docstring. |
| 6 | `tests/conftest.py:21` | If `before` no longer exists, `os.chdir(before)` raises `FileNotFoundError`; the guard's message is lost and the directory is not restored. Read from the code, not probed. Rare. | 75 | Optional: restore to `request.config.rootpath` on that error. |
| 7 | `tasks/TASK_REVIEW_T385.md`, Auto decisions | Stale at this commit: "No code is changed", and a `Paused:` hook message is committed. | 100 | Update at close-out. |

### Security review
No `confirmed` and no `needs_validation` lead. The diff is test code only. The new test starts `pytest` with an argument list (no shell), in `tmp_path`, with a 60 s limit. No untrusted input, secret or network reaches it. The guard changes directory only to the path it read itself. `MANIFEST` does not list `tests/`.

### What was run (`TMPDIR=/var/tmp/t385-review`, removed afterwards)
- `tests/test_agent_ws_no_proc_t353.py tests/test_cwd_guard_t385.py tests/test_plugin_names.py tests/test_merge_settings_agent_ws_t353.py`: `40 passed in 21.50s`.
- `--setup-show`: the guard is set up before `monkeypatch` and torn down after it.
- Old `test_agent_ws_no_proc_t353.py` (from `main`) with no guard: the next test fails, `FileNotFoundError: [Errno 2] No such file or directory` (AC 1 reproduced).
- Same old file with the guard: `2 passed, 1 error`, the error on the offender (AC 2 holds).
- `test_cwd_guard_t385.py` beside an empty `conftest.py`: `1 failed` (the new test depends on the guard).
- Probes that the guard handles correctly: chdir then delete, chdir then assertion failure, `monkeypatch.undo()` after a raw chdir (all caught); `try/finally`, `setUp`/`tearDown`, `setUpClass`/`tearDownClass` with restore, autouse `monkeypatch.chdir` (all pass).
- `--co -q .claude/hooks/tests tests`: `8508 tests collected`. Collection only; the full suite was not run.
- Not from this diff, but it bears on AC 3 and AC 4: `test_ac3_one_path_outside_the_list_and_a_skip_answer_stays_blocked` (`.claude/hooks/tests/test_auto_verify_skip_pass.py:112`) is intermittent. It failed in 2 of 6 invocations, with different parameters: 1 failure at this commit (run after `test_agent_ws_t345.py`), 2 on a clone of `main`. Four runs of the file alone at this commit passed (`222 passed`). Error seen: `assert 0 == 1` / `len([])` at `tests/test_auto_verify.py:217`.

### Round 2

Reviewer: qa-expert, fresh context, 2026-11-27. Commit `70a8e83c83af9dd5f8e8a7c82a281da46cfb0fe1`, diff `main...70a8e83c` (`main` = `99251646`). Records checked against AC 1-4; code unchanged since round 1.

**Verdict: FAIL.** One P1: the recorded cause for 5 of the 13 failing tests is wrong, so AC 4 is not met. The fix is text only. No P0, no code defect found beyond round 1.

Round 1 findings: 1 (AC 3 record) closed, with the limit that the full run was not repeated here. 2 (AC 4 list) partly closed, see finding 8. 7 (stale lines) closed. 3-6 are open by Auto decision 3; the quoted rule is at `skills/code-review/SKILL.md:148`.

#### P1

8. `tasks/TASK_REVIEW_T385.md`, AC 4 table, `test_bugfix_evidence_parity.py` row (conf. 100). The record says the gate answers with its "Auto-mode gate — cannot push/merge" block, that the cause is not confirmed, and that it waits for "a diagnosis outside an `[admin]` session". All three are wrong.
   - Actual answer (captured from `merge_gate.main()` with the test's own tables): `[hook:pre_bash] Parked-ticket gate — cannot push/merge:` / `• cannot tell what this command brings in while T379 is parked (T380) — run `git merge <branch>` or `git push` on its own, or resume the ticket`. The "Auto-mode gate" text only appears in the source listing that pytest prints in the traceback.
   - Cause: `GateSandbox` replaces `KANBAN`, `TASKS_DIR` and `TRACE_DIR`, but not `worktree_tasks_dirs()`. So `parked_blockers` reads the real `../wt-t379/tasks/TASK_REVIEW_T379.md`, which holds the T379 parked line.
   - Proof: with a throwaway plugin that sets `merge_gate.worktree_tasks_dirs` to return `[]`, the file gives `5 passed in 0.11s`; without it, `5 failed`.
   - Waits for: T379 to stop being parked, or a test change that isolates `worktree_tasks_dirs` (not in this diff; the `[admin]` session is not the cause shown by this proof).
   - Failure case: a reader waits for the end of the `[admin]` session, and the 5 tests still fail for any session while a ticket is parked in a worktree. Action: correct the row.

#### P2
None new.

#### P3

9. AC 4 note on the intermittent test (conf. 100): "on `main` too (2 of 6 runs)" misreads round 1. The 2 of 6 invocations were the total: one at `c3e1fee2` and one on a clone of `main` (2 failures in it).
10. Evidence, "Negative cases hold" (conf. 100): "New test before the guard: `1 failed`" fails only because `tests/conftest.py` did not exist (`FileNotFoundError` at `shutil.copy`; the trace shows the run came before the file was written). The behaviour proof is the run beside an empty `conftest.py`: `1 failed` on `'left the working directory changed' in ...`, with `test_next - FileNotFoundError`. Reproduced here; record that one.
11. Evidence, "Full smoke suite still green" (conf. 75): ticked pass while the note says the suite is not green, and the full run is on `c3e1fee2`, with `main` `0e231a32` as the base, not `99251646`. The head commit adds only `memory/learnings.md` and this file (checked below).

#### What was run (`TMPDIR=/var/tmp/t385-review`, removed afterwards)
- The six files that hold the 13 failures, at `70a8e83c`: `13 failed, 115 passed in 2.84s`; the 13 names match the AC 4 table.
- Causes in rows 1-5 of that table match the output: `46,057 / 42,000 chars`; `first extra item: 'T346'`; `2 text(s) lost from docs.html`; `{'repository-layout': 157}`. `git diff --stat main...fix/t379-agent-ws-wiring -- site` shows `site/docs.html`.
- `0e231a32` has no `parked_blockers` in `.claude/hooks`, which fits "None of them failed on `0e231a32`" (that run was not repeated).
- `tests/test_agent_ws_no_proc_t353.py tests/test_cwd_guard_t385.py`: `2 passed in 0.34s`.
- 12 test files that cover docs, memory, guides and repo layout: `287 passed in 18.51s`.
- `--co -q .claude/hooks/tests tests`: `8508 tests collected`, equal to 13 + 8490 + 5 in the AFTER line.
- Not run: the full suite. The probe run (`12 failed, 6143 passed`) was not checked.

### Round 3

Reviewer: qa-expert, fresh context, 2026-11-27. Commit `b72c8edaa21f7c02ed6c64274d860783a71fca3e`, diff `main...b72c8eda`; corrections `70a8e83c..b72c8eda` (this file only). `git diff c3e1fee2..b72c8eda -- tests` is empty.

**Verdict: PASS.** No P0 or P1. Findings 8, 9, 10 and 11 are answered.

- P2 (conf. 100), AC 4 table row `test_bugfix_evidence_parity.py` and the note under the table: both cite `T386`, but no such ticket was found on the boards of the main checkout, `wt-t385` or `wt-t379`, in their `tasks/`, or in a commit message. Register it (the sandbox isolation and the intermittent test) before the close-out, or drop the ID.
- P3 (conf. 100), `Checks:` line: the round 2 FAIL sits in the `tests` clause; it belongs under `reviews`.

Run here (`TMPDIR=/var/tmp/t385-review`, removed afterwards):
- New test beside an empty `conftest.py`: `1 failed` on `'left the working directory changed'`, with `test_next - FileNotFoundError`.
- `test_bugfix_evidence_parity.py`: as is `5 failed` (Parked-ticket gate); with `worktree_tasks_dirs` patched to `[]`, `5 passed`; in a temp clone at `0e231a32`, `5 passed`. `git grep parked_blockers 0e231a32 -- .claude/hooks` finds nothing.
- `tests/test_agent_ws_no_proc_t353.py tests/test_cwd_guard_t385.py`: `2 passed in 0.30s`.
- Not run: the full suite, the six-file by-file run, the intermittent test.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_cwd_guard_t385.py` (new), with the guard in `tests/conftest.py`. After the fix: `2 passed in 0.32s` with the former offender |
| Verification command run | ☑ pass | Full run on `c3e1fee2`: `13 failed, 8490 passed, 5 skipped` — the 13 also fail alone (AC 3, AC 4 above) |
| Negative cases hold | ☑ pass | New test beside an empty `conftest.py` (no guard): `1 failed`, run again after round 2. Guard in place, offender unfixed: `2 passed, 1 error` on the offender. Reviewer: the old offender with no guard makes the next test fail with `FileNotFoundError` |
| verify | ☑ pass | /verify by the user, session b69d4b89-9c88-4c1f-b038-b4332acabb2b, commit 3e8ab0edad9b33c216f805bd68877f638b65c92a |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | The 3 test files and both test folders that the guard or the offender can touch |
| Full smoke suite still green (no regression) | ☑ pass | No regression, which is what this row asks; the suite is not fully green. Full run on `c3e1fee2` (no test code changed since) against base `0e231a32`: 99 failures fell to 13, and each of the 13 fails alone too. Not compared with a full run of current `main` |
| **Companion score (easy-verifier)** | ☑ N/A | not run yet |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | test code only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | test code only |
| **UI: Responsiveness at target viewports** | ☑ N/A | test code only |

---

## User verify, 2026-11-29

PASS for the guard and the fix, driven through `pytest` in a scratch export of `3e8ab0ed` with new probe tests.
As shipped, the former offender and a following test: `2 passed`. Offender un-fixed, guard on: `2 passed, 1 error`, the error on the offender.
Guard removed too: the following test fails with `FileNotFoundError`. Well-behaved `chdir` tests pass; an offender that also fails its own assert shows both.
Still open, seen again (round 1 findings 3 and 4): a module-scoped fixture, or a test in `.claude/hooks/tests`, still leaves the directory deleted and the next test errors.
Not exercised: the full suite (AC 3), on this commit or on current `main`.
The auto verify run of 2026-11-27 stays recorded in `Not done:` above.

## Demonstration

**BEFORE**: 2026-11-27, unchanged `main` (`0e231a32`), full run: `99 failed, 8323 passed, 5 skipped, 384 subtests passed in 776.21s`.

**AFTER**: 2026-11-27, full run on `c3e1fee2`: `13 failed, 8490 passed, 5 skipped, 390 subtests passed in 532.43s`.

**DELTA**: A full test run now fails only tests that also fail alone, so a branch can be compared with `main` without about 90 false failures.

**WITNESS**: the Supervisor ran both full runs; the reviewer reproduced the offender and the guard (auto-checked, not /verify).
