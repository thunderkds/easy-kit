# TASK_REVIEW — T205: A verify pass counts only for the task's own code

**Status: in progress. This is not a final report.**

## Auto decisions

Mode: auto
1. A working-tree pass counts only for the task's own code, bound by the task's local branches and the board row's branch (as already coded at `1ce91532`) — DEBATED: (a) task branches and row branch (Advocate 1: (a), older ancestors only when the row names a branch; Advocate 2: (a), the rule as coded; Advocate 3: (a), no unverified branch covered by a newer one) ⚠ decided for you — please review
2. The gap all three Advocates named (the gate never compares the merged ref with the verified code) is not fixed here: follow-up T389 — SAFER OPTION: it is outside this task's criteria and gets its own test first ⚠ decided for you — please review
3. The board row asks for the branch in the run record; the build compares branches instead and adds no record field — SAFER OPTION: no record format change, and old records keep working ⚠ decided for you — please review
4. T205 resumed by session `13cedc16` — RULE: `docs/claude-md/tracks.md` § Stops that stay
Resumed: 2026-11-28 — the user answered "just continous the work [admin]" to the request to rebuild this branch; read as a yes. Rebuilt on `main` `7aac19b4` as `fix/t205-verify-row-branch-v2`; the old branch `fix/t205-verify-row-branch` is kept at `ae0535a1`. The one conflict (`merge_gate_guard.py`) keeps both the T379 and the T205 entry
5. No change log line in this branch: the board title says the run record carries the branch, and no record field was built (decision 3) — RULE: `tests/test_site_changelog.py:27` "may be listed (any board task may) but need not be"
Checks: tests `python3 -m pytest .claude/hooks/tests -k "merge_gate or t205 or t210 ..."` — 1365 passed, 2 failed: `test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` (also fails on `main`, T385) and `test_ac3_the_merge_gate_is_byte_identical_to_main` (fails on any gate change until merged); reviews — not run (parked) (auto-checked, not /verify)
Memory: nothing new
Not done: `code-review`, `security-review`, reviewer, auto verify, `tracks.md` sentence and change log line from the guide's file list, merge (admin: after the auto verify pass)

## So far

- The gap reproduced on `main` at `a03dcb34` in scratch repos.
- `.claude/hooks/tests/test_t205_verify_row_branch.py` against unchanged code: `7 failed, 8 passed` (the 7 failures are the gap).
- The gate change and its tests are committed (`1ce91532`); one test fixture update is committed with this report.
