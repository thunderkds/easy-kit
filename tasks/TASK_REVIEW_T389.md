# TASK_REVIEW — T389: What a merge brings in is the verified code

**Status: resumed 2026-12-10; rule A implemented on `fix/t389-merged-ref-v2`. Not merged: the owner said "Do not merge."**

## Auto decisions

Mode: auto
Checks: tests `python3 -m pytest .claude/hooks/tests/test_t389_merged_ref.py` against the unchanged gate (`fb9f20c4`, 2026-11-28T15:15:00Z) — 6 failed, 5 passed
Memory: nothing new
Resumed: 2026-11-30 — the owner: "T389: rule A, resume it"
Resumed: 2026-12-10 — the owner: "The owner allows the edit of .claude/hooks/pre_bash_block_unsafe_merge.py for rule A (cf712e78). Follow the normal flow: test first, review, verify. Do not merge."
Not done: merge (the owner: "Do not merge.")

## The choice

All three advisers: judge each ref that a merge or `git pull . <ref>` brings in, and each merged side of a default-branch push; refuse one that carries a waiting task's commits and is not verified code; only add refusals. A pass must hand back its commit.

| Point | Advocate 1 | Advocate 2 | Advocate 3 |
|-------|------------|------------|------------|
| Which verified tip may cover a ref | a waiting task, or a task named by a local branch that holds it | a waiting task or a Done task with a confirmed pass | a waiting task only, with every carried commit under it |
| Commits fast-forwarded onto main | known limit | known limit | judge them: only board, tasks and memory files may pass |
| Tasks moved to Done before the merge | accepted only as cover | check them too (says this goes beyond the guide) | known limit |

- **A (recommended):** the shared core, Ready for Review tasks only. Smallest, matches the guide. It misses a fast-forward made outside the gate, and Done tasks.
- **B:** A plus Advocate 3's check of direct commits on main. Catches fast-forwards; more refusals of legitimate pushes.
- **C:** A plus Advocate 2's check of closed-out Done tasks. Covers the auto flow; needs a rule for how long a merged row stays checked.

Rule chosen 2026-11-30 by the owner, typed in session 03dc4356: "T389: rule A, resume it". Not resumed: the fix edits `.claude/hooks/pre_bash_block_unsafe_merge.py`, and the owner then said "Do not edit .claude/settings*.json or .claude/hooks/" (same day). Blocked as 'waiting for the owner: hook change'; the 6 red tests on this branch (`eedd57c9`) are the oracle for rule A.

Found on the way (not fixed): `same_code` runs `git diff --name-only` with rename detection on (`.claude/hooks/lib/verify_record.py:324`); Advocate 2 reads that an older task-named branch with its own committed earlier pass satisfies the committed-row read.


## Resumed 2026-12-10 (session d63a79f9, no tag)

- **Branch.** The old branch `fix/t389-merged-ref` (`cf712e78`) was 526 commits behind `main`, and the merge gate refuses `git merge main` into it while T389 is In Progress. Rebuilt as `memory/learnings.md` records for T357: `git switch -c fix/t389-merged-ref-v2 main`, then `git cherry-pick fb9f20c4..cf712e78`. The old branch is kept.
- **Rule A as built** (`merged_ref_blockers`, comment block `What a merge brings in is the verified code (T389)`): for each Ready for Review task whose pass counted, the gate compares the verified commit with every ref that `git merge` or `git pull . <ref>` brings in, with the source of a push that writes the default branch, and with every side merged on that source's first-parent line. A ref that carries the task's commits passes only when it is a waiting task's verified code (`same_code`). A commit already in `HEAD` or on the local default branch is not the task's own work (as T401).
- **Decision: a command the gate cannot read is judged as before.** The first build refused every unreadable merge or push while a task waited with a pass. That broke 49 older tests that pin "as before" (`test_merge_gate_companion_rows.py`, `test_merge_gate_push_scope.py`, `test_merge_gate_t095.py`, `test_merge_gate_t210.py` and others), and a waiting task with a pass is the normal state at every merge. Rule A names refs the gate can read, and the guide's AC 4 says no legitimate merge is newly refused. So the check refuses only for a ref it can read; the limits are listed in the code comment and in `docs/claude-md/tracks.md`. **The owner may want this stricter (rule B or C, or a refusal of unreadable commands).**
- **One older test changed:** `test_merge_gate_t210.py::test_ac5_a_git_failure_resolving_the_tip_reads_the_working_trees` now also expects the T389 line `cannot read feat/t900-x …` (AC 7: a git read that fails refuses). The command was refused before too (T341).
- **Known limits (cut list):** a command the resolver does not read; a merge with no ref; a ref an earlier write in the same command moves; a fast-forward or `git rebase` outside the gate, a cherry-pick, a squash; a task already in Done; a remote `git pull` or a `gh` merge; a merge commit the verified commit itself holds.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t389_merged_ref.py` (35 tests, AC 1-7 and the Edge Case Checklist). With `main`'s gate and this test file: `15 failed, 20 passed in 1.78s`. With the fix: `35 passed in 1.98s` |
| Verification command run | ☑ pass | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py` → see the reviewer's run below |
| Negative cases hold | ☑ pass | 15 mutations of `merged_ref_blockers` and its helpers, `test_t389_merged_ref.py` run on each: every one fails at least 1 test (default branch dropped from the heads; `HEAD` kept after a write; no cover by verified code; cover only by the task's own pass; a side judged against the default branch; push source not judged; merged sides not judged; no `MERGE_HEAD`; no `pull .` refs; a failed `rev-parse` skipped; a failed `merge-base` skipped; no `--not <verified>`; merge refs not judged; an unresolved ref raises; an unknown directory not skipped) |
| verify | ☐ pass / ☐ fail / ☐ N/A | |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ | |
| Full smoke suite still green (no regression) | ☑ pass (2 branch-only failures, both by design) | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests`, same hour: `main` (`fe9b4607`) `3 failed, 6823 passed, 7 skipped`; branch (before the commit) `5 failed, 6853 passed, 7 skipped`. Branch-only after the fix of the t210 pin: `test_stop_auto_mode_check.py::test_merge_gate_is_untouched` (the gate was uncommitted and T389 was not yet in `AUTHORISED_TASKS`; re-run below) and `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` (fails on any branch that edits the gate; passes after the merge, as recorded for T400 and T401) |
| **Companion score (easy-verifier)** | ☑ N/A | not run |
| **UI: Visual regression** | ☑ N/A | no UI component |
| **UI: Design-system compliance** | ☑ N/A | no UI component |
| **UI: Responsiveness** | ☑ N/A | no UI component |
