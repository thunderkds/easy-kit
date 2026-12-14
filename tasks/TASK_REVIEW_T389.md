# TASK_REVIEW — T389: What a merge brings in is the verified code

**Status: Ready for Review 2026-12-13; rule A on `fix/t389-merged-ref-v2`, `upgrading` (T413 + T414) merged in (`f9c6eed9`), review round 9 PASS at `98a8296e`. Merge: into `upgrading` only (the owner, 2026-12-13), not `main`.**

## Auto decisions

Mode: auto
Checks: tests `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py` — `99 passed` with the fix; `69 failed, 30 passed` with the fork-point gate (`fe9b4607`); the guide's Verification Command `182 passed in 10.21s`; full suite `4 failed, 9798 passed, 7 skipped` (none from T389); `code-review` and `security-review` run; 6 independent review rounds, round 6 PASS at `effba7d0`; 2026-12-13, after the merge of `upgrading` (`f9c6eed9`) and the test_ac6 leave (`8f3b68b4`, narrowed in `98a8296e`): review round 8 FAIL (R8-1), round 9 PASS at `98a8296e`; the seven gate and task test files `276 passed`; full suite on `8f3b68b4` (`python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests`) `1 failed, 9844 passed, 8 skipped` — the one failure, `test_find_kanban_section_on_real_current_board`, reads the live board and fails on `main` too
Memory: at merge (the Supervisor's pass): `memory/MEMORY.md:335` "merged ref still unchecked (T389)", `memory/learnings.md:3204` and `tasks/TASK_REVIEW_T205.md:74` become stale; a decision entry for rule A and its limits
Resumed: 2026-11-30 — the owner: "T389: rule A, resume it"
Resumed: 2026-12-10 — the owner: "The owner allows the edit of .claude/hooks/pre_bash_block_unsafe_merge.py for rule A (cf712e78). Follow the normal flow: test first, review, verify. Do not merge."
Resumed: 2026-12-13 — the owner: "T389: A … un-park it, run a fresh auto verify on its branch, and when review and verify have passed on that code merge it into upgrading, never into main."
1. A merge, pull or push command the check cannot read is judged as before T389, not refused — DEBATED: judge as before (Advocate 1: refuse, but only a command that can still write the default branch or `HEAD`; Advocate 2: judge as before, and offer a later ticket for unreadable pushes; Advocate 3: judge as before) — re-run 2026-12-14 (the earlier Advocates fell outside the trace window): judge as before, 2 of 3 (Advocate 1: (b) refuse an unread command that can still write the default branch or `HEAD`, naming `git pull . sneaky && echo done` and `git push origin sneaky:main && echo done` as unread forms that pass; Advocate 2: (a), T341 already refuses an unread merge and rule A is "no barrier to a command written to avoid it"; Advocate 3: (a), `test_ac4_what_the_check_cannot_read_is_judged_as_before` pins it and AC 4 forbids new refusals of legitimate merges) ⚠ decided for you — please review; the owner, 2026-12-14: keep "judge as before" for decision 1, and register the two unreadable forms as a new Backlog ticket (T421)
2. The one legitimate push this refuses (the default branch fast-forwarded to a branch that had merged it, after the task forked) stays a stated limit with its remedy (merge the waiting task's verified code first), not fixed — DEBATED: keep the stated limit (Advocate 1: keep it; the remote-tracking ref and the reflog can be moved by the model, and `git ls-remote` breaks the offline rule of the check; Advocate 2: keep it; `git ls-remote` gated by `_admin_repo_refusal` is the only sound source and would still leave a commit that was never pushed refused; Advocate 3: keep it, change no code) — re-run 2026-12-14: keep the stated limit, 3 of 3 (Advocate 4: (a), the remote-tracking ref and the reflog can be moved, `ls-remote` breaks `OFFLINE = True`; Advocate 5: (a), the case is rare in this flow and a hook change would void round 9 and the verify; Advocate 6: (a), `test_r4_limit_main_fast_forwarded_past_the_tasks_fork_point` pins the refusal and the remedy) ⚠ decided for you — please review
Not done: merge (admin: after the auto verify pass; into `upgrading` only, by the owner, 2026-12-13: "merge it into upgrading, never into main"); auto verify: ☑ pass (session fb5ca97b-ac5b-4284-857e-bd312f367396, commit 20cbfabf57514d7b89ec8de6ebd096f1bbd8f0e7, log .claude/verify-runs/T389-20cbfabf5751.log); round 8/9 P3 notes R8-2 (the guide names `agents/common-infrastructure.md`, removed by T414), R8-3 and R9-1 (the T389 leave in test_ac6 has no end and its test pins 2 of the folder's other files), for after T415
Closed: row moved to Done 2026-12-14 — auto verify pass (session fb5ca97b-ac5b-4284-857e-bd312f367396, commit 20cbfabf57514d7b89ec8de6ebd096f1bbd8f0e7); Gates 5 and 6 checked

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
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t389_merged_ref.py` (99 tests: AC 1-7, the Edge Case Checklist, and the findings of review rounds 1-5). With the fork-point gate (`fe9b4607`) and this test file: `69 failed, 30 passed in 5.72s` (the 30 are the negative cases: what must still pass). With the fix (`effba7d0`): `99 passed`. |
| Verification command run | ☑ pass | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py` → `118 passed in 5.18s` (independent review run, 2026-12-10, commit 99238c0b). The 118 passed hide the P1 findings below: no test builds a stacked-on-merged task or a main-into-branch push. Round 2 (independent review, 2026-12-10, commit 52e6f1cf, same command): `137 passed in 5.75s`. The 137 passed hide the P1 below: no test names a branch for another task at the verified commit. Round 3 (independent review, 2026-12-10, commit 4316f3ec, same command): `161 passed in 7.43s`. The 161 passed hide two P2 gaps: no test pushes a source that the default branch already holds, and 2 mutants that make the prefilter unsound survive. Round 4 (independent review, 2026-12-10, commit eb972088, same command): `171 passed in 7.99s`. The 171 passed hide two P2 items: a waiting task cut from a main commit that main holds only as a second parent (after a fast-forward of main) makes a legitimate `git push origin main` refused, and 3 mutants of the round 3 `own` / first-parent-line code that turn a legitimate push into a refusal survive. Round 5 (independent review, 2026-12-10, commit f0f84245, same command): `175 passed in 8.22s`. The 175 passed hide one P2 test gap: 6 of 71 mutants that change a verdict on a constructed repo survive (the `closed_out` flag of the cover, both ways; `HEAD` as a head; the `on_main` and `len(words)` tests of a push with no refspec word; a pull option value), while the code itself is right in each. Round 6 (independent review, 2026-12-10, commit effba7d0, same command): `182 passed in 8.58s`. No hidden gap found: the 7 new tests kill the 5 round 5 mutants |
| Negative cases hold | ☑ pass | Mutation set `/tmp/claude-1000/s/203214616127/scratchpad/mutate3.py`: 56 mutants of `merged_ref_blockers` and its helpers, `test_t389_merged_ref.py` on each: 53 fail a test; the 3 that survive are one check read twice (breaking both copies fails a test). The review rounds 4 and 5 mutants (8) each fail a test (round 6, independent). Negative tests: the verified code merges and pushes in every form (AC 4), a branch with none of the task's commits merges (AC 5), and the differential probe of round 5 found 0 of 18100 events weaker than the fork-point gate (AC 6). |
| verify | ☑ pass | auto-run by hook, session fb5ca97b-ac5b-4284-857e-bd312f367396, commit 20cbfabf57514d7b89ec8de6ebd096f1bbd8f0e7, log .claude/verify-runs/T389-20cbfabf5751.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed: the new block `merged_ref_blockers` and helpers (`pre_bash_block_unsafe_merge.py` 3731-3860), the `passed` out-parameter of `has_filled_verify_row` and `committed_verify_row`, the `_gate` wiring (4143-4193), the changed t210 pin, `merge_gate_guard.py`, `tracks.md`. Not reviewed: the rest of the gate, except `_push_default_sources` and `_git_actions` (read, because the new code calls them). Differential probe of the same events through `main`'s hook and the branch hook: see the section below. Round 2 (52e6f1cf): the diff `99238c0b..52e6f1cf` and the whole branch diff, read against AC 1-7; the new helpers `_branches_below`, `_lines_of`, `_default_push_sources` and the three new exemptions; the `_gate` wiring read again. Differential probe: 411 command shapes x 5 constructed states = 2055 events through `main`'s hook and the branch hook (section `Independent review round 2`). Round 3 (4316f3ec): the whole branch diff, the round 2 fixes (`52e6f1cf..4316f3ec`), `_merged_sides` proved and checked on 6215 random sides, 733 command shapes x 5 constructed states = 3665 events through both hooks, 55 mutants (section `Independent review round 3`). Round 4 (eb972088): the whole branch diff, the round 3 fixes (`4316f3ec..eb972088`: the `own` rule, heads and `line` arguments, comments and `tracks.md`) read against AC 1-7 and the Edge Case Checklist; 1084 command shapes x 8 constructed states = 8672 events through both hooks (0 weaker); 68 mutants and a control; cost on constructed repos (up to 400 merges: 10 to 12 git calls) (section `Independent review round 4`). Round 5 (f0f84245): the whole branch diff against AC 1-7 and the Edge Case Checklist; the round 4 diff `eb972088..f0f84245` (one comment block, `tracks.md`, 4 tests; no logic change) read line by line; 1810 command shapes x 10 constructed states = 18100 events through the merge-base copy of the hook and the branch hook (0 weaker); 400 random histories (one waiting task, legitimate merges and pushes only) and 300 random out-of-gate merge sequences; 71 mutants of the new block (section `Independent review round 5`). Round 6 (effba7d0): only the diff `f0f84245..effba7d0` (7 new tests, two limit sentences in a comment and in `tracks.md`); `git diff f0f84245 effba7d0 -- .claude/hooks/pre_bash_block_unsafe_merge.py` has only comment lines; the logic of the hook was not re-probed (section `Independent review round 6`) |
| Full smoke suite still green (no regression) | ☑ pass (4 failures, none from T389) | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests` at `eb972088` (the last logic change; later commits change tests, comments and docs only): `4 failed, 9798 passed, 7 skipped, 710 subtests passed in 571.82s`. The 4: `test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]`, `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (both fail on `main` too), `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` (fails on any branch that edits the gate; passes after the merge, as for T400 and T401), `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` (fails on `main` too: `1 failed` in the main checkout). |
| **Companion score (easy-verifier)** | ☑ N/A | not run |
| **UI: Visual regression** | ☑ N/A | no UI component |
| **UI: Design-system compliance** | ☑ N/A | no UI component |
| **UI: Responsiveness** | ☑ N/A | no UI component |


## Independent review (2026-12-10, commit 99238c0b)

**Verdict: FAIL.** The change never allows a command that `main`'s gate refuses (AC 6 holds, 0 of about 315 probed events weaker). But the merged-side rule refuses legitimate pushes of the default branch in two ordinary situations (AC 4 and AC 5 broken), and a few commands that bring in a waiting task's unverified commits still pass. Fix the two P1 findings, update the one red pin test, then re-review.

Method: read by hand (the Skill tool was not used). Reviewer: fresh context, repo only. Probes ran in temp repos under the reviewer's scratch directory, built with the fixtures of `test_merge_gate_t210.py`, never in a checkout. The same event went through `main`'s copy of the hook (`git show main:.claude/hooks/pre_bash_block_unsafe_merge.py`, unchanged since the merge base) and the branch copy; `lib/` is the same for both.

### Findings

| Severity | Where | Finding | Suggested action |
|----------|-------|---------|------------------|
| P1 | `pre_bash_block_unsafe_merge.py:3840-3846` (sides loop, `heads=[first]`) | A push of the default branch is refused while a waiting, verified task is stacked on a branch that a merge commit already put on main (guide Edge Case 1, with the lower task already Done). Repro: T900 waiting with a pass, its branch reset onto `feat/c` plus one commit; `git merge --no-ff feat/c` on main; `git push origin main` is refused with `T900: cd247273ca7b (merged into main by 3db45e79a279) brings in commits of the task` (main's gate: allow). The side is `feat/c`'s tip, which is an ancestor of T900's verified commit but not of the merge's first parent. The push stays refused after T900's own verified code is merged too. The remedy in the text ("merge the verified code first") cannot help. | Judge a side only for commits that belong to the task (for example a base counts only when it is not in the default branch's history before the verified commit's fork, or only when a branch named for a waiting task holds it), not for every shared commit that is outside the merge's first parent. Add a test: waiting task stacked on a Done task's merged branch, then `git push origin main`. |
| P1 | same lines | A merge of `main` into a branch makes a later push of that branch or of main refused (guide Edge Case 2; AC 5: a ref with none of the task's commits is judged as before). Repro: `chore/b` forked from base; main gets one commit; T900 forks from the newer main, one commit, pass; `git merge main` into `chore/b`; then `git push origin chore/b:main` is refused with `T900: 5641a9d7e639 (merged into chore/b by 9ea0e2d36cfb) brings in commits of the task`, and after a fast-forward of main to `chore/b`, `git push origin main` is refused the same way. The "commit" is main's own commit that T900 also holds. `git merge chore/b` and `git pull . chore/b` pass (the ref check uses the default branch as a head). `test_edge_main_merged_into_another_branch_is_not_the_tasks_work` covers only the ref path. | Same fix as above. Add a test for the push path (`chore/b:main` and main after a fast-forward). |
| P2 | `pre_bash_block_unsafe_merge.py:3830-3832` | `git pull -s ours . sneaky`, `-X ours`, `-X theirs`, `--strategy ours`, `-m msg` pass (main's gate: allow too). The option's value is read as the first word, so `words[:1] == ["."]` fails and no ref is judged. This is the plain `git pull . <ref>` form of the guide's central question (b), only with one option. T380's own reading at line 3710 (`words[words.index(".") + 1:]`) handles it. | Read the pull the way T380 does, or skip the value of each pull option that takes one. Add the forms to a test. |
| P2 | `pre_bash_block_unsafe_merge.py:3344` (shared `_push_default_sources`), used at 3834 | Pushes the reader returns None for are judged as before: `git push origin HEAD:main` from a detached HEAD on `sneaky` (source `HEAD` becomes None), and any push flag outside `SCOPED_PUSH_FLAGS` (`--atomic`, `-o x`, `--tags`, `--prune`, `--signed`, `--push-option=x`, `--repo=origin`, `--receive-pack=x`). Probe: `git push --atomic origin sneaky:main` passes, `git push origin sneaky:main` is refused. The guide's limit list names "an unknown push flag" but not a detached HEAD. | For the T389 check, treat a detached `HEAD` as the commit `HEAD` names. Consider refusing, while a pass counts, a push the reader cannot read when the command also names `:main` (cheap, and it only adds refusals). At least add the detached form to the cut list in the code comment and in `tracks.md`. |
| P2 | `pre_bash_block_unsafe_merge.py:3813-3828` | A ref that an earlier action in the same command creates or moves is not judged: `git branch tmp sneaky && git merge tmp`, `git fetch . sneaky:tmp && git merge tmp`, `git fetch . sneaky && git merge FETCH_HEAD` all pass. It is a documented limit, but T380 refuses exactly this shape (`PARKED_UNCLEAR`), and the fix is small: a merge ref that does not resolve (or is `FETCH_HEAD`) after an earlier write in the same command, while a pass counts, is a refusal. It adds refusals only. | Refuse it, or keep it as a limit and say so to the owner as a choice. |
| P2 | `.claude/hooks/tests/test_merge_gate_guard.py:179` | A third branch-only red test that the Evidence row "Full smoke suite" does not list: `test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` pins the `AUTHORISED_TASKS` tuple, and the branch added `T389` to the tuple in `merge_gate_guard.py` without the pin. Full hook suite, this review: `4 failed, 6858 passed, 7 skipped`; `main` fails 2 of the same 4 files (`test_agent_guide_dedup.py` AGENTS.md hash, `test_kanban_section_parsing.py` real board). The 4 are those 2, `test_t324 ... byte_identical_to_main` (by design) and this pin. | Add `"T389"` to the tuple and a `# T389 added` comment line in that test, as T410 did. Fix the Evidence row. |
| P2 | `pre_bash_block_unsafe_merge.py:3794, 3840-3846` | Cost of a default-branch push: no cap. `rev-list --first-parent --merges --not <verified>` lists every merge on the pushed line that the verified commit does not hold, and each merge costs 2 `merge-base` calls (plus one `git diff` inside `same_code` when a side is judged), per waiting task. Measured, one waiting task, `git push origin main`: 50 merges, 120 `_git` calls, 0.32 s; 200 merges, 420 `_git` calls, 1.38 s; `main`'s gate 0.02 s. This repo has 324 first-parent merges on `main`, so an old waiting task costs seconds per push, and several waiting tasks multiply it. Each git call has a 5 s timeout, so a slow disk turns into the "cannot read" refusal. | Bound the walk: also pass the default branch's remote-tracking ref to `--not` (only unpushed merges matter), or cap the count and refuse with a clear line. |
| P2 | `test_t389_merged_ref.py` (whole file) | Test gap against the guide's checklist ("every new condition has a test that fails without it"). The Evidence row says 15 mutants all fail a test. A fresh set of 32 mutants of the new block (scratch copy) shows 21 survive. The ones that matter: only the first merge commit of the pushed line judged; only the first side of an octopus merge judged; `git pull . a b` judging only `a`; pull ref `+x` / `x:y` forms; `HEAD` allowed as a head for a push source; a generic exception returning no refusal (AC 7 for a non-git failure); the `closed_out` flags of the three `covers` calls (T410's board row); `OFFLINE` not set; `passed[0]` versus `passed[-1]`. The real code is right for the ones I probed by hand (two merges, octopus sides, `pull . a b`): the gap is in the tests only. | Add the five or six tests that kill these. See the mutation list below. |
| P3 | `memory/decisions.md:3083`, `memory/MEMORY.md:335`, `tasks/TASK_REVIEW_T205.md:74` | Stale: "merged ref is still not compared (T389)". Supervisor-owned; the guide's checklist asks for the grep. `tracks.md` and the code comments are updated. | Supervisor updates the memory line after the merge. |
| P3 | `pre_bash_block_unsafe_merge.py:3772-3777` | `_carries_unverified` returns [] as soon as the ref is the verified code of any waiting task, even if that ref also carries another waiting task's commits that are not that task's verified code (task X verified on top of task Y's unverified commit). The code comment says so ("two stacked waiting tasks each merge their own verified code"). It is a design choice; the owner may want it named as a limit. | Name it in the cut list. |
| P3 | `pre_bash_block_unsafe_merge.py:4176` | `passes[tid] = passed[0]`: with two branches of one task, each with its own pass at a different commit, only the first pass is compared; a merge of the second branch is refused although it is verified code. Rare. | Keep every pass per task, or name it as a limit. |
| P3 | `tracks.md` (T389 paragraph) | Limits list omits: a detached `HEAD` push source, a pull from a local path (`git pull ./ sneaky`, `git pull /abs/path sneaky`), a ref that an earlier write in the same command makes. | Add them. |
| P3 | `tasks/TASK_GUIDE_T389.md` | Edge Case and Completion Checklist boxes are all unticked; the Evidence row `verify` is blank. Expected before Stage 5. | Tick at Stage 5. |

### Acceptance Criteria (real output)

| AC | Verdict | Check and output |
|----|---------|------------------|
| 1 | PASS, one gap | `git merge sneaky`, `git merge <hash>`, `git pull . sneaky` each: main `None`, branch refused `T900: sneaky brings in commits of the task, but it is not the code its verify pass is for (commit 364747e46398) ... (T389)`. Gap: `git pull -s ours . sneaky` passes (P2). |
| 2 | PASS | `git merge older` and `git pull . older` refused; `git push origin older:main` refused; `feat/t900-x~1:main` refused. |
| 3 | PASS, with the documented limit | `git push origin main` after `git merge --no-ff first` (outside the gate) refused; three merges after the bad one, still refused; an octopus whose second side is `sneaky` refused. A fast-forward made outside the gate is the documented limit. |
| 4 | FAIL | The verified code (name, hash, `pull .`, push after merge) and later report-only commits pass (`test_ac4_the_verified_code_still_merges[4 shapes]` and the T205 AC 5 tests, in the 118 passed). But the guide's own intent, "no legitimate merge is newly refused", breaks for the stacked-on-Done push (P1). |
| 5 | FAIL | `git merge chore/other` and the unrelated-merge push pass. But a branch with `main` merged into it, pushed as `chore/b:main`, is refused although it carries none of the task's own commits (P1). |
| 6 | PASS | 103 command shapes (merge, pull, push, `-C`, `cd`, quoting, octopus, `--continue`, `bash -c`, `eval`, substitutions) times 3 constructed states (verified task, task with a committed report after the pass, two stacked waiting tasks) = 309 events through both hooks: `WEAKER (main refuses, branch allows): []` in all 3 states; 93 events newly refused, each with a T389 line (checked). Also read: the diff of `has_filled_verify_row` and `committed_verify_row` only adds an out-parameter; `note()` cannot raise because both pass shapes need a 40-hex commit (`USER_LINE`, `ROW_COMMIT`). |
| 7 | PASS, one gap | The refusal names the task, the ref and 12 characters of the verified commit. A failed `rev-parse` of the ref, and a failed `merge-base`, refuse with `cannot read ... (T389)` (tests + mutants 13 and 27 killed). A generic exception path returns a refusal in the code, but no test pins it (mutant 14 survives). |

### Security review (Risk High)

(a) **Does it ever allow what `main` refuses?** No. The new check only appends to `blockers`. Differential run: 309 events, 0 weaker (AC 6 row). The edits in `has_filled_verify_row` and `committed_verify_row` add `passed.append(...)` after the existing decision, and `committed_verify_row`'s `note()` wrapper returns `found` unchanged; an unexpected exception there returns False as before (fail closed). In `_gate`, `passes[tid]` is set only in a new `elif` after the old branches. The `OFFLINE` flag is set and reset in a `try/finally`, and the T380 save/restore of the same global is not interleaved.

(b) **Can a ref that carries a waiting task's unverified commits still be merged or pushed to the default branch?** Judged and refused: `git merge <name>`, `git merge <hash>` (full and 8-character), `git pull . <ref>`, `git pull . +ref`, `git pull . ref:dst`, an octopus `git merge a b`, `git merge --continue` (reads `MERGE_HEAD`), `git push <remote> main` after a merge commit (any depth of the first-parent line; octopus sides), `git push <remote> <ref>:main`, `+ref`, `refs/heads/ref`, `sneaky~0`, `-f`, `--force-with-lease`, `--dry-run`, with `-C`, `cd`, `--no-pager`, `-c`. Still passing (same as `main`): `git pull -s ours . ref` and the other pull options with a value (P2); `git push --atomic|-o|--tags|--prune|--signed ... ref:main`, and a detached `HEAD:main` (P2); `git branch tmp ref && git merge tmp`, `git fetch . ref:tmp && git merge tmp`, `git merge FETCH_HEAD` after a fetch (P2); `git pull ./ ref`, `git pull /abs/path ref` (P3, "remote pull"); a fast-forward, rebase, cherry-pick, reset or squash outside the gate (documented). `git merge` of something the resolver cannot read is already refused by T341, not by T389.

(c) **Is a legitimate merge or push newly refused?** Yes, two cases, both P1: a push of the default branch while a waiting task is stacked on a branch that is already merged by a merge commit; and a push of a branch that has `main` merged into it, or of main after fast-forwarding to it, while a waiting task forked from a newer main. The cause is the same in both: a side is judged against its merge's first parent only, so a commit that is in the default branch or in a merged lower task counts as the waiting task's own commit. Merges by name or by `git pull .` are not affected (their heads include the default branch).

(d) **Cost.** Linear in the merge commits on the pushed first-parent line that the verified commit does not hold, times waiting tasks, with no bound (P2): 50 merges 0.32 s, 200 merges 1.38 s against 0.02 s today. A merge command costs 1 `rev-parse` and 1 or 2 `merge-base` calls per ref and waiting task. No network access: `OFFLINE_ENV` is set (a test for it does not exist).

Other security notes: arguments reach git as `rev-parse --verify --quiet <ref>^{commit}` and `merge-base --all <tip> <sha>` with a resolved hash for `tip`/`sha`, except `rev-list ... <source> --not <sha>` where `source` is the resolved hash (the `tip` of `_incoming_commit`), so a ref that starts with `-` is never passed on (`_merge_sources` skips `-` words, `_push_default_sources` refuses a source that starts with `-`). The refusal text puts the user's ref name into the block reason: the text goes to the model, not to a shell. No finding.

### Mutations (scratch copy, `.claude/hooks` copied under the reviewer's scratch directory; the worktree was not touched)

32 mutants of the new block and its wiring, each run against the three files of the verification command (118 tests). Mutants run with `-x`; a first batch hit T380's twin lines by text match and was discarded, then redone limited to the T389 region.

- Killed (11): any head to all heads; octopus-only sides (`len(words) > 3`); no `--not <verified>`; `--continue` unjudged; `--continue` key changed; unread read becomes allow; `HEAD` kept after a write; first ref only of a merge; rev-parse failure returns None; one task's pass dropped; default branch also a head for sides.
- Survived (21): failed `merge-base` (exit 128) read as no shared commit; any base to all bases; only the first merge-base; `git pull . a b` judges only `a`; pull `+ref` not stripped; pull `ref:dst` not stripped; only the first side of an octopus merge; no `--first-parent`; `HEAD` also a head for a push source; generic exception returns allow; `OFFLINE` not set; `covers` default `closed_out=False`; user line allowing `closed_out` (two places); `passed[-1]`; the `tasks` argument ignored; only the first task named for a merge ref; only the first merge commit of the line judged; an unresolved push source `break` instead of `continue`; sides judged against every task. Of these, "unresolved ref returns the stdout of a failed command" and the `break` for a single refspec are equivalent. The rest need a test (P2 above).
- Control (no-op mutant): survived, as it must.

### Commands run (all in temp repos or read-only)

- Verification command: `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py` → `118 passed in 5.18s`
- Full hook suite in the worktree: `4 failed, 6858 passed, 7 skipped, 704 subtests passed in 372.26s`; on `main`, the same two files that fail there (`test_agent_guide_dedup.py`, `test_kanban_section_parsing.py`) fail: `2 failed, 266 passed` for those four test files; the other two failures are branch-only (P2 above; the T324 one is by design).

## Response to the independent review of `99238c0b` (round 1, FAIL)

| Finding | Action |
|---------|--------|
| P1-1 a push of `main` refused when the waiting task is stacked on a branch that a merge commit already put on `main` | Fixed. A local branch that names one other task and that the verified commit holds is not the task's own work (`_branches_below`). An older part is not judged once the pushed ref holds the verified commit itself. Tests `test_p1_1_*` (3). A lower branch that names no task is still refused as an older part (AC 2 cannot tell the two apart); the remedy is to merge the verified code first. |
| P1-2 `git push origin chore/b:main` refused when `chore/b` merged `main` | Fixed. For a merged side, a commit on the first-parent line of the local default branch is not the task's work. Test `test_p1_2_*`, and `test_edge_a_side_cut_from_a_commit_the_first_parent_holds_*`. |
| P2-1 a `git pull` option value before the `.` | Fixed (`words.index(".")`, as T400). Test `test_p2_1_*` (4 options). |
| P2-2 push forms not judged | Fixed for any `src:main` word whatever the flags, a detached `HEAD:main`, and `--all` / `--mirror` (`_default_push_sources`). Tests `test_p2_2_*`. Still a limit: a push with no refspec and a flag `_push_default_sources` does not read. |
| P2-3 a ref that an earlier write in the same command makes | Not changed: the Debate of 2026-12-10 keeps "judged as before" (decision 1 above). Listed in the code comment and in `tracks.md`. |
| P2-4 `test_merge_gate_guard.py` pin | Fixed: T389 added to the pinned tuple. |
| P2-5 cost of a push | Reduced: `same_code` now runs only for a ref that carries commits, so a side costs one `git merge-base`. No cap; the cost line is in the code comment. The remote-tracking ref is not used as a bound, because the model can move it. |
| P2-6 surviving mutants | 19 tests added. 36 mutants of the new block (`/tmp/claude-1000/s/203214616127/scratchpad/mutate2.py`), `test_t389_merged_ref.py` run on each: 0 survive. |
| P3 stale lines in `memory/` and `TASK_REVIEW_T205.md` | For the memory pass at merge (the Supervisor's; not merged in this session). |


## Independent review round 2 (2026-12-10, commit 52e6f1cf)

**Verdict: FAIL.** The branch hook never allows what `main`'s hook refuses (AC 6 holds: 0 of 2055 probed events weaker), and the round 1 P1-2 and P2-1 to P2-4 fixes hold. But one of the round 1 fixes (P1-1, `_branches_below`) opens a one-command bypass of AC 1, 2 and 3: a local branch that carries a task ID in its name and points at the verified commit (or at the older commit) switches the check off for every ref past or below it. Two ordinary situations still refuse a legitimate push (AC 4), and the survivors of my mutants show test gaps that the response table says are closed. Fix the P1, then re-review.

Method: read by hand (the Skill tool was not used). Reviewer: fresh context, repo only. Probes ran in constructed temp repos built with the fixtures of `test_merge_gate_t210.py` and driven through the hook's real `main()`, never in a checkout. The same event went through `main`'s copy of the hook (`git show main:.claude/hooks/pre_bash_block_unsafe_merge.py`; identical to the merge base `fe9b4607`, and `lib/` is identical) and the branch copy. Probe scripts, copies and mutants live under the reviewer's scratch directory (`/tmp/claude-1000/s/203214616127/scratchpad/r2`). The worktree was not touched (`git status` clean after the run).

### Findings

| Severity | Where | Finding | Suggested action |
|----------|-------|---------|------------------|
| P1 | `pre_bash_block_unsafe_merge.py:3792-3797` (`_branches_below`), used at 3818-3820; `_ref_task_id` at 1198 | The exemption "a local branch that names one other task and that the verified commit holds" is switched on by a branch name. Nothing checks that the name is a real or a Done task. Repro (verified T900, `sneaky` one commit past it): `git merge sneaky` is refused. After `git branch feat/t999-x feat/t900-x` (a branch at the verified commit), `git merge sneaky`, `git merge HASH`, `git pull . sneaky`, `git push origin sneaky:main` all pass, and so does `git push origin main` after `sneaky` was merged outside the gate. A branch named `t012` (no such task on the board) does the same. The older-part case too: `git branch x-t999 OLDHASH`, then `git merge OLDHASH` and `git push origin OLDHASH:main` pass. This defeats AC 1, 2 and 3 in one command. It is not weaker than `main` (main allows all of it), but the round 1 code (`99238c0b`) refused every one of these shapes, so the round 1 fix opened it. The limit line in the code comment and in `tracks.md` ("a branch named after another task that holds the commits") does not say that one stray branch lifts the refusal. It can also happen by accident: a branch for the next task cut from the verified tip, before its first commit. | Make the exemption depend on a fact the model cannot create with `git branch`: for example only a lower branch whose task ID is Done on the board and whose tip the default branch already holds (the stacked-on-merged case of P1-1). Add tests: a branch named for an unknown task at the verified commit, and at an older commit, must not lift AC 1 and AC 2. If the owner accepts the limit, say so in the limits list in plain words and drop the P1. |
| P2 | `pre_bash_block_unsafe_merge.py:3812-3813` (`loose`, `heads` hold the default branch) | AC 1 holds only while the verified commit is not yet in the default branch. Merge the verified code first (the gate passes it), then merge the ref one commit past it: both pass. State: T900 still in Ready for Review, `git merge feat/t900-x` merged, then `git merge sneaky` (sneaky = verified commit plus one unverified commit) passes, and `git push origin main` passes (the side `sneaky` has the base V, which the first parent holds). 411 shapes in that state: 0 newly refused. Cause: commits past the verified commit are never shared with it, so only the shared part can be judged, and T401 says a shared commit in the default branch is not the task's work. It cannot be told apart from a chore branch cut from main after the merge. | Name it in the limits list ("a ref past the verified commit, once the verified commit is in the default branch") and in `tracks.md`. A fix needs a branch-ancestry signal; accept it or park it. |
| P2 | `pre_bash_block_unsafe_merge.py:3818-3820` | The round 1 P1-1 fix works only while the lower branch still exists and names a task. Probe: T900 verified on top of `feat/t777-lower`, lower merged into main by a merge commit, then the lower branch deleted (routine after a merge): `git push origin main` is refused again (`T900: 17c8fe1e0419 (merged into main by ecdb2f22...)`; `main`'s gate: allow). The same push passes while the branch exists. A lower branch that names no task is refused too (the response table says so). The remedy in the text (merge the verified code first) works (exemption 3), but it forces T900 to merge before main may be pushed, which AC 4 says is not asked. | Same fix as the P1: judge the lower side by a board fact (a Done task whose merge the default branch holds), not by a live branch name. At least add the deleted-branch case to the limits list. |
| P2 | `pre_bash_block_unsafe_merge.py:3835-3847` (`_default_push_sources`), `3320-3326` (`_push_default_sources`) | AC 3 holds only for push shapes the reader knows. With a task's unverified side merged into main outside the gate, these pass: `git push --atomic origin main`, `-o x origin main`, `--follow-tags origin main`, `--tags origin main`, `--prune`, `--porcelain`, `--signed=if-asked`, `--push-option=x`, `--repo=origin main`, `--force-with-lease=main:abc origin main`, and `--atomic origin` (no refspec). The same push without the flag is refused. `--force-with-lease=ref` and `--follow-tags` are common. The response table says the limit is "a push with no refspec and a flag the reader does not read"; a plain `main` refspec with such a flag is also open. | In `_default_push_sources` also take a positional word with no colon (after the remote) that is the default branch, `HEAD` or the current branch as a source: an option value such as `x` does not resolve and is skipped. Add a test with `--atomic origin main`. |
| P2 | `pre_bash_block_unsafe_merge.py:3827-3832, 3895-3897` | Cost of a default-branch push is still unbounded, linear in the merge commits that the verified commit does not hold, per waiting task, and the `git merge-base` calls get slower with a deeper history. Measured, one waiting task, `git push origin main`, constructed repos: 100 merges `0.19 s` (121 git calls), 400 merges `1.48 s` (421 calls), 1200 merges `10.85 s` (1221 calls); `main`'s gate `0.01 s`. This repo: 324 first-parent merges, about 4 ms per `git merge-base`, so a task parked for 300 merges costs about 1.2 s per push, times the number of waiting tasks. The hook has no timeout entry in `.claude/settings.json`, so a harness default applies; a hook that times out does not block. | Cap the walk (refuse with a clear line over N merges) or bound it with the commits since the default branch's remote-tracking ref. The response table's reason against the remote-tracking ref (the model can move it) holds for a bound that allows; a cap that refuses is safe. |
| P2 | `test_t389_merged_ref.py` (whole file) | The response table says 36 mutants, 0 survive. My 40 mutants of the new code: 14 survive, 12 of them real gaps (list below): the loose-bases `any` versus `all`; the `closed_out` flags (two mutants); the failed reads of `rev-list` and `for-each-ref` (AC 7 for the new reads: the real code refuses, no test pins it); `merge-base` exit code 128 read as "no shared commit"; only the first waiting task judged; `--first-parent` dropped; `--mirror`; the `+` of a refspec; `OFFLINE` not set; `refs/` instead of `refs/heads` in the branch listing. | Add the tests that kill them (mutation list below). |
| P3 | `pre_bash_block_unsafe_merge.py:3746` | One comment line is about 140 characters long (the file's other comment lines stop near 100); the block 3743-3749 repeats one idea in two sentences ("What else holds a commit" and "For a merged side these are"). | Reflow. |
| P3 | `docs/claude-md/tracks.md` (T389 paragraph), code comment 3761-3767 | The limits list omits: a ref past the verified commit once the verified code is in the default branch (P2); a lower branch that was deleted; a plain `main` push with a flag the reader does not know; `git pull` from a path is listed, a detached `HEAD` push is now judged and not listed (fine). | Add them. |
| P3 | `memory/decisions.md:3083`, `memory/MEMORY.md:335`, `tasks/TASK_REVIEW_T205.md:74` | Still stale ("merged ref is still not compared (T389)"). Supervisor-owned. | The memory pass at merge. |
| P3 | `tasks/TASK_GUIDE_T389.md` | Edge Case and Completion Checklist boxes unticked; Evidence row `verify` blank. Expected before Stage 5. | Tick at Stage 5. |

Round 1 findings, re-checked by hand:

| Round 1 finding | Round 2 state | Evidence |
|-----------------|---------------|----------|
| P1-1 push refused with a waiting task stacked on a merged branch | **Partly fixed.** Fixed when the lower branch still exists and names a task, and once the verified code is merged too (exemption 3). Not fixed when the lower branch is deleted or names no task (accepted by the response as a stated limit, with a working remedy). And the fix opened the P1 above. | probes `c: waiting task stacked on UNNAMED merged lower` (refused), `c: then the verified code merged too` (passes), `c: named lower merged, branch present` (passes), `c: ... branch DELETED after merge` (refused) |
| P1-2 push of a branch that merged `main` refused | **Fixed.** | probe: `git push origin chore/b:main`, `git merge chore/b`, `git pull . chore/b`, and `git push origin main` after a fast-forward to `chore/b`: all pass, same as `main`. Mutant "line not passed" killed. |
| P2-1 `git pull -s ours . ref` | **Fixed.** | `-s ours`, `-X theirs`, `--strategy ours`, `--no-edit`, `--no-rebase` all refused. Mutants "pull skips first ref", "pull only first ref", "no dot requirement" killed. |
| P2-2 push forms not judged | **Mostly fixed.** `src:main` under any flag, a detached `HEAD:main`, `--all` and `--mirror` are judged. A plain `main` refspec under an unknown flag is not (P2 above). Mutant "--mirror dropped" survives. | probe table below |
| P2-3 ref made by an earlier write in the same command | **Accepted as a stated limit** (the Debate of 2026-12-10). Probed: `git branch tmp sneaky && git merge tmp` passes, as on `main`. | differential state `verified`, 0 weaker |
| P2-4 `AUTHORISED_TASKS` pin | **Fixed.** | `test_merge_gate_guard.py` passes (554 passed in the 7 related test files; the 1 failure is the by-design `test_t324 ... byte_identical_to_main`) |
| P2-5 cost | **Not fixed, reduced.** `same_code` no longer runs for every side. No cap (P2 above). | cost table |
| P2-6 surviving mutants | **Not closed.** 14 of my 40 survive. | mutation list |

### Acceptance Criteria (real output)

| AC | Verdict | Check and output |
|----|---------|------------------|
| 1 | PASS with two caveats | Verified T900, `sneaky` one commit past: `git merge sneaky`, `git merge HASH`, `git pull . sneaky`, `git pull -s ours . sneaky`: `main` allows, branch refuses with `T900: sneaky brings in commits of the task, but it is not the code its verify pass is for (commit ...) ... (T389)`. Caveats: a branch named for another task at the verified commit lifts it (P1); it does not hold once the verified commit is in the default branch (P2). |
| 2 | PASS with the P1 caveat | `git merge OLDHASH`: `main` allows, branch refuses. After `git branch x-t999 OLDHASH` it passes (P1). |
| 3 | PASS with two caveats | `git push origin main` after `sneaky` was merged outside the gate: refused. `git push origin sneaky:main`, `HEAD:main` detached, `--all`: refused. Caveats: the P1 branch name; a push under a flag the reader does not know, `--atomic origin main` etc. (P2). |
| 4 | PASS for the verified code, with two refused legitimate pushes | The verified code by name, hash, `pull .`, `push origin feat/t900-x:main`, with a committed report, and the push after merging it: all pass (probe `c: verified code incl. committed report`). Newly refused although legitimate: a push of main when the waiting task is stacked on a merged lower branch that was deleted, or that names no task (P2); the remedy works. |
| 5 | PASS | A branch with `main` merged in: `chore/b:main`, `merge chore/b`, `pull . chore/b`, and `push origin main` after the fast-forward all pass. Unrelated merges (before and after the verified merge, a side cut from an older main) pass. `git merge chore/other` passes. |
| 6 | PASS | 411 command shapes (merge, pull, push, `-C`, `cd`, `--no-pager`, env prefix, `bash -c`, `eval`, `;`, `&&`, `git fetch . x:tmp && git merge tmp`, `git branch tmp x && git merge tmp`, `--continue`, `--abort`, `--squash`, `-s ours`, `+ref`, `refs/heads/ref`, `ref~0`, `--atomic`, `-o`, `-f`, `--dry-run`, `--all`, `--mirror`) x 5 constructed states (verified; branch at the verified commit; verified code merged; sneaky merged; older part merged) = 2055 events through both hooks: `WEAKER (main refuses, branch allows): []` in all 5 states; 252 events newly refused (104, 0, 0, 31, 117), each with a T389 line, none with another difference. Read also: the `_gate` wiring only adds `passes[tid] = passed[0]` in a new `elif` and one `blockers.extend(...)`; `has_filled_verify_row` and `committed_verify_row` only append to a list after the old decision (`PASS_COMMIT` is the same pattern as `ROW_COMMIT`, so `note()` cannot raise on a pass the old code accepted); `_is_ancestor` reports any git error as False, so every new git read fails toward refusal. |
| 7 | PASS, test gap | The refusal names the task, the ref and 12 characters of the verified commit. Forced failures (a `_git` stub returning exit code 128): `rev-list --merges` -> `cannot read git rev-list of ... (T389)`; `rev-list --first-parent main` -> `cannot read the default branch ... (T389)`; `merge-base` -> `cannot read git merge-base of ...`; `for-each-ref` -> refused by the T205 path (`the local branches cannot be read`). No test pins the first two and the last (mutants "lines_of never raises" and "lines_of None -> []" survive). |

### Security review (Risk High)

(a) **Does the branch hook ever allow what `main`'s hook refuses?** No. The new check only appends to `blockers`; the `_gate` change adds one `elif` and one `extend`; the two verify-row readers add an out-parameter that is written after the old decision; `merged_ref_blockers` catches `Exception` and answers with a refusal line; `OFFLINE` is reset in `finally`. Differential: 2055 events, 0 weaker, 5 states.

(b) **Can a waiting task's unverified commits reach the default branch in a form the gate reads?** Yes, in these ways, none of them weaker than `main`:
 - Exemption 1 (`_branches_below`): one `git branch NAMEWITHTASKID VERIFIEDCOMMIT` lifts the refusal for every ref past the verified commit, and `git branch NAMEWITHTASKID OLDCOMMIT` for the older parts (P1). The ID need not be a task on the board (`t012` works). Only `refs/heads` count; a tag or a remote-tracking ref does not (the mutant with `refs` instead of `refs/heads` survives the tests, the real code is right).
 - Exemption 2 (first-parent line of the default branch, `line`): not abusable inside the gate. A commit of the task on that line got there by a fast-forward or direct commit outside the gate, already a stated limit. Merges by name, by hash and by `pull .` are judged before they reach it.
 - Exemption 3 (an older part is not judged once the pushed ref holds the verified commit): sound. The side is an ancestor of the verified commit, and the verified commit is an ancestor of the pushed ref, so the side adds nothing beyond it; the verified commit's own way in is still judged (as a side, as the pushed ref, or inside a larger side that carries the verified commit plus an unverified one: probe `b3: chore/x holds V+1 via nested merge` refused for `push main` and for `push chore/x:main`). The mutants "exempt3 removed", "only tip<=V", "only V<=source" are killed.
 - Past-verified commits once the verified code is in main (P2): two plain commands, `git merge feat/t900-x` then `git merge sneaky`, pass.
 - Unchanged and stated: flags the push reader does not know with a plain `main` refspec (P2), a ref made by an earlier write in the same command, a fast-forward or `git rebase` outside the gate, a cherry-pick, a squash.

(c) **Is a legitimate merge or push newly refused (AC 4, AC 5)?** AC 5 no. AC 4: a push of the default branch while a waiting task is stacked on a lower branch that was merged and then deleted, or that names no task (P2). The text names the remedy, and it works.

(d) **Cost.** See the P2 and the table:

| merges on the pushed line | hook time (branch) | git calls | `main`'s hook |
|---------------------------|--------------------|-----------|----------------|
| 100 | 0.19 s | 121 | 0.01 s |
| 400 | 1.48 s | 421 | 0.01 s |
| 1200 | 10.85 s | 1221 | 0.01 s |

Mostly `git merge-base` (one for each merge commit and waiting task); 3 `rev-list`, about 9 `rev-parse`. A merge command costs 1 `rev-parse` and 1 to a few `merge-base` calls per ref. No network access: `OFFLINE_ENV` is set (no test pins it).

Other notes: arguments reach git only as resolved hashes or refs that do not start with `-` (`_merge_sources` skips dash words; `_push_default_sources` refuses a source that starts with `-`; `_default_push_sources` skips dash words). The user's ref name is put into the refusal text, which goes to the model, not to a shell. No finding.

### Mutations (scratch copy of the whole hooks directory, `projB` under the scratch directory; the worktree file was not touched)

40 mutants of the new code, `test_t389_merged_ref.py` (54 tests) run on each with `-x`, plus one control.

- Killed (26): `line` ignored; the heads test ignored; exemption 3 removed; exemption 3 with only the first half; with only the second half; exemption 1 removed (`below` empty); own task allowed as a lower branch; no ancestor-of-verified test for the lower branch; reversed ancestry; pull with no `.` required; pull skipping the first ref; pull judging only the first ref; any `src:main` word dropped; the `refs/heads/` target form dropped; `--all` dropped; `same_code` cover dropped; cover always on; sides without `--not`; sides judged against the default branch; the pushed source not passed to the side check; `line` not passed; only the first side of a merge; only the first merge of the line; the pushed ref itself not judged; a generic exception returning no refusal; `HEAD` kept after a write.
- Survived (14): loose bases `any` changed to `all`; `refs` instead of `refs/heads` in the branch listing; `--mirror` dropped; `+` not stripped in the `src:main` loop (matters for `--atomic origin +sneaky:main`); `_lines_of` never raises on a failed exit code; `_lines_of` returns `[]` on a failed read; `closed_out` forced True; `closed_out` forced False; `--first-parent` dropped from the sides read; only the first waiting task judged (`sorted(...)[:1]`); `merge-base` exit code 128 accepted as "no shared commit"; `OFFLINE` not set; and two equivalent ones (no dedupe of sources, which the final `dict.fromkeys` repeats; an unresolved ref returning the stdout of a failed command, which cannot be empty on exit code 0). The 12 real survivors are the P2 test gap.
- Control (no-op mutant): survived, as it must.

### Probes (summary)

| Probe | `main` | branch |
|-------|--------|--------|
| verified T900, `git merge sneaky` (one past) | allow | refused (T389) |
| same, after `git branch feat/t999-x feat/t900-x` | allow | **allow** (P1) |
| `git merge OLDHASH` | allow | refused (T389) |
| same, after `git branch x-t999 OLDHASH` | allow | **allow** (P1) |
| same with a branch `t012` | allow | **allow** (P1) |
| `git merge feat/t900-x`, then `git merge sneaky` | allow, allow | allow, **allow** (P2) |
| stacked on unnamed `feat/c` merged: `push origin main` | allow | refused (P2, stated); allow after the verified code is merged too |
| stacked on `feat/t777-lower` merged, branch present: `push origin main` | allow | allow |
| same, branch deleted | allow | refused (P2) |
| `chore/b` with main merged in: `push origin chore/b:main`, `merge chore/b`, `pull . chore/b`, `push origin main` after ff | allow | allow (P1-2 fixed) |
| `sneaky` merged outside, `push --atomic origin main`, `--follow-tags`, `--tags`, `-o x`, `--prune`, `--force-with-lease=main:abc` | allow | allow (P2); `push origin main`, `-q`, `--no-verify`, `--force-with-lease`, `refs/heads/main` refused |
| `pull -s ours . sneaky`, `-X theirs`, `--strategy ours` | allow | refused (P2-1 fixed) |
| `git fetch . sneaky:tmp && git merge tmp`, `git branch tmp sneaky && git merge tmp` | allow | allow (stated limit) |

### Commands run (all in constructed temp repos or read-only)

- Verification command: `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py` -> `137 passed in 5.75s`
- Related files: `test_merge_gate_guard.py test_stop_auto_mode_check.py test_t324_test_run_not_work.py test_merge_gate_t210.py test_merge_gate_companion_rows.py test_merge_gate_push_scope.py test_merge_gate_t095.py` -> `1 failed, 554 passed in 24.24s` (the one failure is `test_t324 ... test_ac3_the_merge_gate_is_byte_identical_to_main`, by design on any branch that edits the gate). The full hook suite was not re-run in round 2.

## Response to the independent review of `52e6f1cf` (round 2, FAIL)

| Finding | Action |
|---------|--------|
| P1 a branch named after another task lifts the check (`_branches_below`) | Fixed by removing the exemption: a branch name is no proof of whose work it is. A branch below a stacked waiting task is an older part again, and the waiting task's verified code merges first (it holds the lower branch). Tests `test_r2_a_branch_named_after_another_task_lifts_nothing` (6 cases) and `test_p1_1_a_lower_branch_is_an_older_part_until_the_verified_code_is_in` (2 cases: the refusal, then the remedy and the push pass). |
| P2 commits on top of the verified commit once the default branch holds it | Stated as a limit in the code comment and in `tracks.md`. |
| P2 a deleted or unnamed lower branch refuses the push again | Gone with the exemption: every lower branch is treated the same. The older-part rule clears the push once the verified code is in (`test_p1_1_*`). |
| P2 push flags | Fixed: a word that is the default branch (or `HEAD` while it is checked out) is a source whatever the flags; a push from the default branch with no refspec word judges it; `--all` and `--mirror` judge it from any checkout. Tests `test_r2_a_push_of_main_is_judged_whatever_the_flags` (8 forms), `test_r2_a_plus_refspec_is_read`, `test_r2_a_push_of_every_branch_from_another_checkout_judges_main`. |
| P2 cost of a push | Fixed: one `git rev-list` for each waiting task; a merged side that enters the verified commit's history only where the first parent does, or on the default branch's first-parent line, is cleared with no git call. Test `test_r2_a_push_of_many_clean_merges_costs_no_git_call_for_each` (6 merge commits, 1 `git merge-base --all`). |
| P2 surviving mutants | 24 tests added in this round. 47 mutants (`/tmp/claude-1000/s/203214616127/scratchpad/mutate3.py`), `test_t389_merged_ref.py` on each: 44 fail a test. The 3 that survive change cost only, never the verdict: the first-parent line is read by the prefilter and again by the exact check (dropping either one leaves the other), and a prefilter that ignores the first parent sends the side to the exact check, which reads the first parent. Not pinned: `closed_out` for the user's own row, and `any` against `all` over several merge bases. |


## Independent review round 3 (2026-12-10, commit 4316f3ec)

**Verdict: FAIL (narrow).** No path found where the branch hook allows what `main`'s hook refuses (AC 6 holds: 0 of 3665 probed events weaker). The new `_merged_sides` prefilter is sound: it never clears a side that the exact check would refuse (proof below, and 0 unsound out of 6215 sides in randomised histories, including criss-cross, octopus and skewed commit dates). All round 2 P1 and P2 fixes hold (the branch-name exemption is gone; push flags and cost are fixed). Two P2 items stay open: (1) AC 3 is bypassed by one push shape after an out-of-gate merge commit (`git push origin sneaky:main` passes, `git push origin main` is refused); (2) the guide's own checklist line "Every new condition has a test that fails without it" is still not met: 22 of 55 mutants survive (plus a control), 9 of them change a verdict, among them 2 that make the prefilter unsound (the response table of round 2 says 44 of 47 fail a test and that the 3 survivors change cost only; these 2 are not among those 3). Fix the two P2 items (or state item 1 as a limit in the code comment and in `tracks.md`), then re-review.

Method: read by hand (the Skill tool was not used). Reviewer: fresh context, repo only. Probes ran in constructed temp repos built with the fixtures of `test_merge_gate_t210.py` (and with `git commit-tree` for exact history shapes), driven through the hook's real `main()`, never in a checkout. The same event went through `main`'s copy of the hook (`git show main:.claude/hooks/pre_bash_block_unsafe_merge.py`; unchanged since the merge base `fe9b4607`, `lib/` shared) and the branch copy. Probe scripts, copies and mutants live under the reviewer's scratch directory (`/tmp/claude-1000/s/203214616127/scratchpad/r3`). The worktree and the main checkout were not touched (`git status` clean in the worktree after the run; no merge, push, pull or rebase).

### Findings

| Severity | Where | Finding | Suggested action |
|----------|-------|---------|------------------|
| P2 | `pre_bash_block_unsafe_merge.py:3897-3906` (push loop: a source is judged with `default` as its head, and its sides only when it is itself the line) | AC 3 is bypassed by naming the merged part as the pushed source. State: T900 verified at V; `sneaky` (V plus one commit) merged into main by a merge commit outside the gate (`git merge --no-ff sneaky`). `git push origin main` is refused (`T900: 98d1b8279e80 (merged into main by 123fc5a36cfd) brings in commits of the task`). But `git push origin sneaky:main`, `git push origin HEAD^2:main`, `git push origin main^2:main` and `git push origin 98d1b827...:main` all pass (`main`'s hook: allow too). The source `sneaky` has the base V, and the default branch holds V (through the merge), so `loose` is empty. The same push puts the unverified commit on the remote `main`. The same with the older part: after `git merge --no-ff older` outside the gate, `git push origin older:main` passes. The code comment lists "a fast-forward made outside this gate" as the limit, not a merge commit, and AC 3's own test (`test_ac3_the_main_push_of_an_unverified_part_is_refused`) uses a merge commit and the plain `main` push. | For a push source that is not the default branch itself, judge it with no default-branch head, and let only the first-parent line of the default branch exempt a base (`heads=[]`, `line` kept). Then `sneaky` has the base V, which is not on the line (it entered through the merge commit), and is refused; `chore/b` that merged `main` has bases on the line and passes (check the AC 5 tests). Add the test: out-of-gate merge, then `push origin sneaky:main`, `HEAD^2:main`, `older:main`. If the owner accepts it, add "a pushed ref that the default branch already holds" to the limit list in the code comment and in `tracks.md`. |
| P2 | `test_t389_merged_ref.py` (whole file), against `_merged_sides` at `pre_bash_block_unsafe_merge.py:3820-3840` | The prefilter's soundness is not pinned by any test. These two mutants of `_merged_sides` survive all 161 tests of the verification command and each makes the prefilter clear a side that the exact check refuses: the subset test changed to "the boundary sets intersect" (the subset operator replaced by `&`); and the boundary of a merge commit taken from its first parent only (`enters` built from `row[1]`). The mutant "always clear" is killed. End to end, with constructed histories (`git commit-tree`): main, then an out-of-gate merge commit whose side holds the task's older commit t1 plus a commit main already has: `git push origin main` is refused by the real hook and allowed by each of the first two mutants. The real code is right (see (b) below); only the test gap is the finding. | Add tests that kill them: a merged side with one boundary shared with the first parent and one not (older part t1 beside a shared commit), and a side that is itself an octopus or merge commit whose second parent holds t1. A randomised check like the one in section (b) is cheap (about 40 lines, no fixtures) and would pin the whole rule. |
| P2 | `test_t389_merged_ref.py`, against `pre_bash_block_unsafe_merge.py:3807` (`base not in line`), `3893-3896` (pull refs), `3857-3859` (push words), `3909` (`for tid in sorted(passes)`), `4247` (`passed[0]`), `3814` (`closed_out`) | More survivors that change a verdict, none pinned (probed through the full check on constructed repos; real code right in each): `git pull . +sneaky` and `git pull . sneaky:x` judged (real: refused; a mutant that stops stripping `+` or `:dst`: allowed); the `line` exemption in the exact check (a side that is a merge of main's older commit and an off-line commit: real allows, a mutant that ignores `line` refuses a legitimate push: 2 mutants); the sides of every waiting task, not the first one only (two waiting tasks, the second one's older commit merged outside the gate: real refuses, a mutant that judges the first task only allows); `git push --atomic origin` from main with no refspec (real refuses, a mutant `len(words) < 1` allows); `HEAD` as a word only while main is checked out (real allows `git push --atomic origin HEAD` from another checkout, a mutant refuses). Also surviving, verdict change possible but not built: `closed_out` forced True or False in the cover (T410's close-out), the two `closed_out` flags of the committed-row note, `passed[-1]` for `passed[0]`, `tasks` ignored in `_carries_unverified`, `line` cut to one commit, an unrelated root commit on the pushed line (exception text instead of a pass). Round 1's response said 0 survive and round 2's said 3 cost-only survive; the mutants here are different ones. | Add one test for each of the nine demonstrated ones (list in the mutation section). Name the rest as accepted, or kill them. |
| P3 | `tracks.md` T389 paragraph; code comment 3761-3770 | The limit lists omit: pushing a ref that the default branch already holds (P2 above, if kept as a limit); moving the default branch by a separate command (`git branch -f main sneaky`, `git update-ref refs/heads/main sneaky`, `git reset --hard sneaky` on main, then `git push origin main`: all pass, as on `main`; they fall under "no merge commit" but name nothing a user would recognise); a merge commit that the verified commit itself holds is in the code comment but not in `tracks.md`. | Add them in plain words. |
| P3 | `pre_bash_block_unsafe_merge.py:3852` (`_current_branch(where) == main`) | AC 7 says "any git read that fails refuses". `_current_branch` returns None when `git rev-parse --abbrev-ref HEAD` fails (and for a detached HEAD), so `on_main` is False and two push forms (`HEAD` as a word; a push from main with no refspec word under an unknown flag) are not judged, with no refusal. Narrow: the plain `main`, `src:main`, `--all` and `--mirror` forms do not use that read. | Treat a failed read (not a detached HEAD) as a refusal, or list it. |
| P3 | stacked task whose lower branch is already merged and Done (`pre_bash_block_unsafe_merge.py:3811`, exemption 3 needs the verified commit in the pushed ref) | Stated, and the remedy works, but it is a legitimate push newly refused, so the owner should know: T900 merged into main by a merge commit and moved to Done, T901 stacked on T900 waiting and verified. `git push origin main` is refused (`T901: 85f296f8a950 (merged into main by cbc4cba3f6b3) brings in commits of the task`; `main`: allow) until `git merge feat/t901-y` (allowed) puts T901's verified code in; then the push passes. While T900 itself still waits (the normal order: merge, push, then close the row), the push passes because T900's verified commit covers the side. Both are in the code comment and in `tracks.md` ("merge the waiting task's verified code first"). | Keep, and confirm with the owner that AC 4 allows this ordering rule. |
| P3 | `memory/decisions.md:3083`, `memory/MEMORY.md:335`, `tasks/TASK_REVIEW_T205.md:74` | Still stale ("merged ref still unchecked (T389)"). Supervisor-owned. | The memory pass at merge. |
| P3 | `tasks/TASK_GUIDE_T389.md` | Edge Case and Completion Checklist boxes unticked; Evidence row `verify` blank. Expected before Stage 5. | Tick at Stage 5. |

Round 2 findings, re-checked by hand:

| Round 2 finding | Round 3 state | Evidence |
|-----------------|---------------|----------|
| P1 a branch named for another task lifts the check | **Fixed.** | Probe with `feat/t999-x` at the verified commit, `t012` at the verified commit and `x-t999` at the older commit: `git merge sneaky`, `git merge HASH`, `git pull . sneaky`, `git push origin sneaky:main`, `git merge OLDHASH`, `git push origin OLDHASH:main` all refused (6 of 6), and `git push origin main` after `sneaky` merged outside is refused. Mutant "exemption removed" is no longer a case: the code is gone. |
| P2 ref past the verified commit once the verified code is in the default branch | **Stated limit, statement present and true.** | State `verified_merged_then_sneaky`: 733 shapes, 0 newly refused (so `git merge sneaky` passes, as stated). The limit is in the code comment (lines 3761-3770) and in `tracks.md`. |
| P2 deleted or unnamed lower branch refuses the push | **Gone with the exemption (uniform rule), stated.** | Probe c4 above (P3 row). |
| P2 a plain `main` push under a flag the reader does not know | **Fixed.** | With `sneaky` merged outside, refused: `--atomic origin main`, `-o x origin main`, `--follow-tags`, `--tags`, `--prune`, `--porcelain`, `--signed=if-asked`, `--push-option=x`, `--repo=origin main`, `--force-with-lease=main:abc`, `--atomic origin`, `--atomic`, `git push`, `git push origin`, `--all`, `-u origin HEAD`, `origin HEAD`, `origin HEAD:refs/heads/main`, quoted `'main'`, `--receive-pack=x`, `--no-thin`, `--force-if-includes`, `-n`, `--verbose`: 25 of 25 refused, `main`: allow. |
| P2 cost of a push | **Fixed.** | Constructed repo, one waiting task, `git push origin main`: 100 merges and 400 merges both 9 git calls (0.01 s and 0.03 s); 200 merges whose sides all enter the verified history at one commit: 12 calls, 0.02 s (one judged side). Real repo, read-only, `_merged_sides` of `main` against `main~50` and `main~300` (324 first-parent merges on the line): 3 calls, 0 judged sides, 0.01 s. Judged sides are bounded by distinct entry points into the verified history, not by merge count. |
| P2 surviving mutants | **Not closed**, new list above. | 55 mutants and a control run, 22 survive (P2 row 3). |
| P3 comment line length | **Fixed.** | No line longer than 110 characters in the T389 block (`awk` over lines 3731-3935). |
| P3 limits list | **Partly fixed**, P3 row above. | |
| P3 memory stale lines, guide boxes | **Open, Supervisor-owned / expected.** | |

### Acceptance Criteria (real output)

| AC | Verdict | Check and output |
|----|---------|------------------|
| 1 | PASS | `git merge sneaky`, `git merge HASH` (full and 8 characters), `git pull . sneaky`, `git pull -s ours . sneaky`, `--no-pager`, `-C`, `cd`, `-c`, env prefix, `;`, `&&`, a subshell: `main` allows, the branch refuses with `T900: sneaky brings in commits of the task, but it is not the code its verify pass is for (commit ...)`. |
| 2 | PASS | `git merge OLDHASH`, `git merge older`, `git pull . older`, `git push origin older:main`: refused. |
| 3 | PASS with one open hole and the stated limits | `git push origin main` after `sneaky` or `older` was merged outside by a merge commit: refused; with every flag form of the round 2 table: refused. Hole: `git push origin sneaky:main` and the other source names after the same merge pass (P2 row 1). Stated limit: a fast-forward outside the gate (`git push origin main` passes, as on `main`). |
| 4 | PASS | The verified code by name, hash, `pull .`, `push origin feat/t900-x:main`, with a committed report after the pass (state `report_commit`), and with main ahead by a merged chore branch: all pass; after the verified code is merged, `git push origin main` and `git merge chore/o2` pass. Newly refused but stated: P3 row "stacked task whose lower branch is already merged and Done". |
| 5 | PASS | `git merge chore/other`, `push origin chore/b:main` where `chore/b` merged only `main`, an unrelated merge before and after: pass. A branch that holds the verified code plus its own commit (`chore/b` that merged `feat/t900-x`): refused, by design (it is "past" the verified commit, and cannot be told from AC 1's ref). |
| 6 | PASS | 733 command shapes (merge, pull, push, `-C`, `cd`, `--no-pager`, `-c`, env prefix, `bash -c`, pipes, `;`, `&&`, subshell, `--squash`, `-s ours`, `--continue`, `--abort`, `+ref`, `refs/heads/ref`, `ref~0`, `ref^`, `@{0}`, hash, 8-character hash, octopus, `fetch . x:tmp && merge tmp`, `branch tmp x && merge tmp`, `update-ref`, `branch -f`, push flags, `--all`, `--mirror`, `--dry-run`, `gh pr merge`) x 5 constructed states (`verified`, `sneaky_merged`, `older_merged`, `verified_merged_then_sneaky`, `report_commit`) = 3665 events through both hooks: `WEAKER (main refuses, branch allows): []` in all 5 states. 754 events are newly refused (234, 55, 231, 0, 234); each has a line that ends in `(T389)`; no event differs in any other line (`other_diff=[]` in all 5). |
| 7 | PASS, one narrow gap | The refusal names the task, the ref and 12 characters of the verified commit. Failed reads refuse with `cannot read ... (T389)` (tests `test_ac7_*`, `test_r2_a_failed_history_read_of_a_push_refuses`, `test_r2_a_merge_base_that_ends_in_an_error_refuses`; the older t210 pin shows the line). Gap: a failed `rev-parse --abbrev-ref HEAD` in `_current_branch` is not a refusal (P3 row). |

### Security review (Risk High)

(a) **Does the branch hook ever allow what `main`'s hook refuses?** No. The new check only appends to `blockers`; the `_gate` change adds one `elif` and one `extend`; `has_filled_verify_row` and `committed_verify_row` write an out-parameter after the old decision (`PASS_COMMIT` has the same shape as `ROW_COMMIT` and `USER_LINE`, so `note()` cannot raise on a pass the old code accepted; if it did, `committed_verify_row` returns False, which refuses); `merged_ref_blockers` answers with a refusal for any exception; `OFFLINE` is reset in `finally` (killed mutant "OFFLINE not set"). Differential: 3665 events, 0 weaker, 5 states. The 161 tests of the verification command pass; the changed older pins (`test_merge_gate_t210.py` AC 5, `test_merge_gate_guard.py`) are consistent with the change: the t210 command was refused before T389 too.

(b) **Is `_merged_sides` sound?** Yes, with the proof and a check.
 - Proof. Let `listed` be the commits that `source` holds and the verified commit `sha` does not (`rev-list source --not sha`). For a listed commit c, `enters(c)` is the set of commits in the history of `sha` that c reaches through listed commits only: the "boundary". The merge bases of a side and `sha` are the maximal common ancestors; each common ancestor lies in the history of `sha` and is reached by some path from the side, and the first commit of that path that is in the history of `sha` is in `enters(side)` and has the common ancestor below it, so every merge base is in `enters(side)`. The prefilter clears a side when `enters(side)` is a subset of `enters(first parent)` united with the default branch's first-parent line. Then every merge base is either an ancestor of the first parent (a boundary of the first parent is its ancestor) or on the line, which is exactly the exact check's "not loose" test (`base not in line and not ancestor of first`). So a cleared side is also cleared by the exact check; the prefilter judges at least as many sides as needed. The exact check's other exits (exemption 3, the cover by a waiting task's verified code) only remove refusals.
 - Check. A randomised oracle (scratch, `prefilter.py`): random DAGs of 13 commits (1 to 3 parents, so merge and octopus commits and criss-cross shapes), a random verified commit, a random pushed source, a random default-branch line; for every side on the source's first-parent line, whether the prefilter clears it while the exact merge-base test finds a loose base. 200 seeds x 40 pairs: 5770 sides, 3475 cleared, 2295 judged, **0 unsound**. With random (skewed) commit dates, 25 seeds x 25 pairs: 445 sides, 0 unsound. The oracle is itself checked: it reports unsound clearings for the mutants "always clear", "intersect" and "first parent only for an octopus merge" and none for the real code and the cost-only mutants.
 - Shapes asked about: criss-cross (random DAGs; and a built case through the full gate: `push origin main` passes, `push origin t-x:main` refused as it must); a side that is inside the verified commit's history (`older_merged`: `push origin main` refused; random DAGs); octopus merge commits (random DAGs; `test_p2_6_every_side_of_an_octopus_merge_commit_is_judged`); a pushed ref that is not the default branch (`chore/b` that merged `sneaky`: `push origin chore/b:main` refused, `chore/b` that merged only `main`: passes). A `--topo-order` read is needed for the recursion (mutant "no `--topo-order`" is killed).
 - What is not sound is not the prefilter but the scope: P2 row 1 (a source the default branch already holds) and the stated limits. A task commit that reached the default branch's first-parent line (fast-forward, `branch -f`, `update-ref`, `reset --hard`, all outside any merge commit) is exempt by `line` and by `HEAD`/default heads, as T401 says; it passes as it does on `main`.

(c) **Is a legitimate merge or push newly refused?** Only the stated case: a stacked waiting task whose lower branch is merged and Done (P3 row; the remedy, merging the waiting task's verified code, works). AC 4 and AC 5 hold on every constructed legitimate shape (the verified code, with a committed report, with main ahead, after merge; a chore merge before and after; a branch that merged main). A branch that holds the verified code plus its own commit is refused by design.

(d) **Cost.** Constant for the common shapes: a push of main costs 9 git calls with one waiting task whatever the number of merges on the line (100, 400: 9 calls); each further waiting task adds 3 (one `rev-list`, one `merge-base`, one `is-ancestor`); each judged side adds a `merge-base` and an `is-ancestor` per base. Worst constructed case (200 merges whose sides enter the history at one commit): 12 calls. A merge or pull command: 1 `rev-parse`, 1 or 2 `merge-base` and 1 `is-ancestor` per ref and waiting task. No network: `OFFLINE_ENV` is set (killed mutant). No finding.

Other notes: arguments reach git as resolved hashes or as refs that do not start with `-`; the user's ref name goes into the refusal text for the model, not to a shell. No finding.

### Mutations (scratch copy of `.claude/hooks` and `tests/cwd_guard.py` under `r3/mut/proj`; the worktree file was not touched)

55 mutants of the new block and its wiring (a first pass of 53 plus two re-written for the `closed_out` of the cover) and one control, each run against `test_t389_merged_ref.py` with `-x`, and the survivors against `test_t205_verify_row_branch.py` and `test_merge_gate_t210.py`; plus one control.

- Killed (33): `merge-base` exit 128 read as "no shared commit"; `any` to `all` over the heads; heads ignored; no loose skip; exemption 3 removed, as `or`, first half only, second half only; the cover by a waiting task's verified code removed; `any` to `all` in the cover; no `--topo-order`; "always clears", "never clears", the default value of the side set emptied; last-parent walk; first side of an octopus only; failed read not raised; unresolved ref raise; push target names (`refs/heads`, `heads/`); `+` not stripped for a push; `--all`/`--mirror` dropped; `HEAD` kept after a write; the default branch dropped from the heads; `--continue` off; `OFFLINE` not set; `tip in judged` dedupe; the pushed tip not judged; sides not judged; sides judged against the default branch; the source not passed to the side check; a generic exception allowing; an unread git read allowing; `rc` of `_lines_of` ignored.
- Survived, verdict change shown (9): pull `+ref` not stripped; pull `ref:dst` not stripped; `line` ignored in the exact check (2 mutants: in the loose list, and not passed to the side check); sides judged for the first waiting task only; `len(words) < 1` for a push from main with no refspec word; `HEAD` word without the `on_main` test; the prefilter subset test as intersection; an octopus merge commit's boundary from the first parent only. (Probes: `test_mutverd.py`, real hook against the mutant on the same constructed repo.)
- Survived, no verdict change found (6 of the other 13): the order of `rows` not reversed; the prefilter without `line`; the prefilter with an empty first-parent set (these three only send more sides to the exact check: cost, 0 unsound in the oracle); `while commit in parents` without the empty-parents test (a root commit on the pushed line gives the "check failed" refusal text instead of a pass; rare, so no test); the colon test of a push word and `words[1:]` for a pull (equivalent).
- Survived, verdict change possible, not built (7 of the other 13): `closed_out` forced True or False in the cover (2), the two `closed_out` flags in the committed-row note (2), `passed[-1]` for `passed[0]`, `tasks` ignored in `_carries_unverified`, `line` cut to its first commit.
- Control (no-op mutant): survived, as it must.

### Probes (summary)

| Probe | `main` | branch |
|-------|--------|--------|
| verified T900, `git merge sneaky`, `merge HASH`, `pull . sneaky`, `pull -s ours . sneaky` | allow | refused (T389) |
| same, after `git branch feat/t999-x feat/t900-x`, `t012`, `x-t999 OLDHASH` | allow | refused (round 2 P1 fixed) |
| `sneaky` merged outside by a merge commit: `push origin main` and 25 flag forms | allow | refused |
| same state: `push origin sneaky:main`, `HEAD^2:main`, `main^2:main`, `HASH:main` | allow | **allow** (P2 row 1) |
| `older` merged outside: `push origin main` / `push origin older:main` | allow / allow | refused / **allow** (P2 row 1) |
| `sneaky` fast-forwarded into main outside: `push origin main` | allow | allow (stated limit) |
| `chore/b` that merged `sneaky`: `push origin chore/b:main`, `merge chore/b`, `pull . chore/b` | allow | refused (all 3) |
| `chore/b` that merged the verified code (plus its own commit): `push origin chore/b:main`, `merge chore/b` | allow | refused (design) |
| verified code, committed row, main ahead: `merge`, `pull .`, `push feat/t900-x:main`, then `push origin main` after the merge | allow | allow (all) |
| T901 stacked on T900, T900 merged and Done: `push origin main` / `merge feat/t901-y` / `push origin main` after it | allow / allow / allow | refused / allow / allow (P3 row) |
| criss-cross history with a branch that merged V: `push origin main` / `push origin t-x:main` | allow / allow | allow / refused |
| after the verified code is merged: `git merge sneaky` | allow | allow (stated limit) |
| `git fetch . sneaky:tmp && git merge tmp`, `git branch tmp sneaky && git merge tmp`, `git branch -f main sneaky && git push origin main`, `git update-ref refs/heads/main sneaky && git push origin main` | allow | allow (stated limit) |

### Commands run (all in constructed temp repos or read-only)

- Verification command: `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py` -> `161 passed in 7.43s` (worktree at `6f9adfcd`; the hook and tests are those of `4316f3ec`, the later commit changes only this file)
- Full hook suite in the worktree: `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests` -> `3 failed, 6902 passed, 7 skipped, 704 subtests passed in 427.93s`. The 3: `test_agent_guide_dedup.py ... [AGENTS.md-ea6ed03e]` and `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (both fail on `main` too: `2 failed, 222 passed` for those files and `test_t324_test_run_not_work.py` run in the main checkout), and `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` (by design on any branch that edits the gate). `test_stop_auto_mode_check.py::test_merge_gate_is_untouched` and `test_merge_gate_guard.py` now pass.
- Differential run: `test_diff.py`, 733 shapes x 5 states, 139 s.
- Randomised prefilter check: `prefilter.py 200 40` -> `sides 5770 cleared 3475 judged 2295 UNSOUND 0`; with skewed dates `prefilter.py 25 25` -> `sides 445 cleared 278 judged 167 UNSOUND 0`.
- Mutation run: `mut.py` -> 33 killed, 22 survived, plus 1 control that survived (as it must).

## Response to the independent review of `4316f3ec` (round 3, FAIL, P2 only)

| Finding | Action |
|---------|--------|
| P2 a merged part pushed under another name (`sneaky:main`, `HEAD^2:main`, `main^2:main`, a hash, `older:main`) passes | Fixed: a pushed ref other than the local default branch itself is judged against the default branch's first-parent line only, not against the whole default branch. Stated in the code comment and in `tracks.md`, with its cost: while a task waits with a pass, a branch that merged the default branch after the task's own merge into it is refused when pushed as the default branch (push the default branch itself). Tests `test_r3_a_merged_part_pushed_under_another_name_is_judged` (3 forms), `test_r3_an_older_part_pushed_under_another_name_is_judged`. With the round 2 gate (`4316f3ec`) the 9 round 3 tests give `4 failed, 5 passed`: the 4 bypass tests fail. |
| P2 the prefilter's soundness is not pinned | Fixed: `test_r3_a_side_that_merged_an_older_part_is_not_cleared_unread` (a side that enters the verified history at the base and at an older part). It kills both unsound mutants (the subset test changed to an intersection; a merge commit's boundary from its first parent only). |
| P2 seven more verdict-changing mutants | Tests for: a local pull `+ref` and `ref:dst` (`test_r3_a_local_pull_refspec_is_read`); the sides of every waiting task (`test_r3_the_sides_of_every_waiting_task_are_judged`); `git push --atomic origin` from the default branch (the `remote-only` case); the `HEAD` word only while the default branch is checked out (`test_r3_head_pushed_from_a_task_branch_does_not_judge_main`). Mutation set (`/tmp/claude-1000/s/203214616127/scratchpad/mutate3.py`): 56 mutants, 53 fail a test. The 3 that survive are one check read twice: the first-parent line and the merge's first parent are read by the prefilter and again by the exact check. Breaking both copies at once fails a test ("line in neither": `1 failed, 87 passed`; "first parent in neither": `1 failed, 87 passed`). |
| P3 limits: a ref the default branch already holds; `git branch -f main`, `git update-ref`, `git reset --hard` then a push | The second is added to the limits in the code comment and `tracks.md`. The first is covered now: a pushed ref that is not the default branch itself is judged against the first-parent line. |
| P3 a failed `_current_branch` read is not a refusal | Not changed: it only decides whether a plain `HEAD` word or a push with no refspec word names the default branch; a failed read leaves the command judged as before. |

Test counts at this commit: `test_t389_merged_ref.py` `88 passed`; with `main`'s gate `63 failed, 25 passed` (the 25 are the negative cases: what must still pass). Verification command plus `test_merge_gate_guard.py`: `216 passed in 8.27s`.

## Independent review round 4 (2026-12-10, commit eb972088)

**Verdict: FAIL (narrow, P2 only).** No P0 or P1. The branch hook never allows what `main`'s hook refuses (AC 6 holds: 0 of 8672 probed events weaker). All three round 3 findings are fixed: the `sneaky:main` bypass (15 push forms now refused), the prefilter pin, and the nine verdict-changing mutants of round 3 (all killed now). The round 3 change is monotone: for a pushed ref other than the default branch itself it only removes an exemption (`heads` goes from the default branch to nothing, and `line` is a subset of what the default branch held), so it can only add refusals; for the default branch itself the arguments are the same as in round 2. Two P2 items stay open: (1) a legitimate push of the default branch is refused in one ordinary shape that no limit statement names (a waiting task cut from a main commit that main holds only as a second parent, after a fast-forward of main to a branch that merged main); (2) three mutants of the round 3 code that each turn a legitimate push into a refusal survive all 171 tests, so "every new condition has a test that fails without it" is still not met for the `own` rule and the first-parent line read. Fix both (state item 1 as a limit with its remedy, or fix it; add three small tests), then re-review.

Method: read by hand (the Skill tool was not used). Reviewer: fresh context, repo only. Probes ran in constructed temp repos built with the fixtures of `test_merge_gate_t210.py`, driven through the hook's real `main()`, never in a checkout. The same event went through `main`'s copy of the hook (`git show fe9b4607:.claude/hooks/pre_bash_block_unsafe_merge.py`, the merge base; `main` has since moved and changed 17 lines of the gate, which I did not use, so the comparison is against the code this branch started from; `lib/` is shared) and the branch copy. Probe scripts, copies and mutants live under the reviewer's scratch directory (`/tmp/claude-1000/s/203214616127/scratchpad/r4`). The worktree and the main checkout were not touched (`git status` clean in the worktree after the run; no merge, push, pull or rebase there).

### Findings

| Severity | Where | Finding | Suggested action |
|----------|-------|---------|------------------|
| P2 | `pre_bash_block_unsafe_merge.py:3814` (`base not in line`), `3841-3846` (`_merged_sides` side loop), used at `3921-3927` | A legitimate push of the default branch is refused while a task waits, in a shape that no stated limit names. State: T900 waits with a pass and was cut from main commit m1 (or merged main in, so its merge base is m1); another branch `other` merged main (merge commit with parents `o1` and m1); main was fast-forwarded to `other` (`git merge --ff-only other`, which the gate allows because `other` carries nothing). Main's first-parent line is now `merge, o1, base`; m1 is only a second parent. `git push origin main`, `git push origin HEAD:main` and `git push origin main:main` are refused: `T900: 0ea43747145a (merged into main by 8d1ee42d50b4) brings in commits of the task` (`main`'s gate: allow). The side is m1, the task's merge base, which is a commit of main and not the task's own work. The same state with `git merge --no-ff other` passes (control). Not new in round 3 (the same refusal at `99238c0b`, `52e6f1cf`, `4316f3ec`; the round 1 P1-2 response covers only a commit that is on the line). The remedy in the text (merge the verified code first) clears it (exemption 3), but it forces T900 to merge before main may be pushed, which AC 4 and AC 5 do not ask. The limit text says only "a branch that merged the default branch after the task's own merge into it". | Fix, or state it in the code comment and in `tracks.md` with its remedy: "a waiting task cut from a main commit that main holds only through a merge commit (after a fast-forward of main to a branch that merged main)". A fix would need a signal that m1 was on main before the merge; if none is cheap, state it. Add the test either way (state, `git push origin main`). |
| P2 | `test_t389_merged_ref.py` (whole file), against `pre_bash_block_unsafe_merge.py:3912-3913` (`line` read), `3917` (`own`) | Three mutants of the round 3 code survive all 88 tests of the new file (and the 171 of the verification command), and each one changes a verdict on a constructed repo: (1) `own` decided by the name word (`source in (main, refs/heads/main)`): after the verified code is merged and a chore branch is merged too, `git push origin pushme:main` where `pushme` is a second branch name at main's tip: real allow, mutant refuse. (2) `own` compared with `HEAD` instead of the default branch: `git push origin main:main` run from the task's worktree after the verified code is merged: real allow, mutant refuse. (3) the first-parent line read cut to the tip (`rev-list --first-parent main -n 1`): main two commits ahead of the task's fork point, `git push origin chore/b:main` with `chore/b` at main's tip plus one commit: real allow, mutant refuse (the push of a branch that holds only main plus a chore commit; AC 5). The real code is right in all three; only the tests are missing. Round 3's response says 53 of 56 mutants fail a test and the 3 survivors are cost-only; these three are not among them. | Add three tests: a second name at main's tip pushed as `name:main` after the verified code is merged; `main:main` pushed from a task worktree after the merge; `chore/b:main` with main ahead of the task's fork point by at least two commits. |
| P3 | `pre_bash_block_unsafe_merge.py:3855-3868` (`_default_push_sources`) | Push forms that write the default branch and are not read, after a task's side was merged into main by a merge commit outside the gate: `git push origin refs/heads/*:refs/heads/*`, `'+refs/heads/*:refs/heads/*'`, `refs/heads/*`, `'refs/heads/m*:refs/heads/m*'`, `'refs/*:refs/*'`, `'*:*'`, and `git push origin :` all pass (`main`: allow too), while `--all` and `--mirror` (the same push) are refused. | Treat a source or target word that holds `*`, or a bare `:`, like `--all`; or add them to the limit list. |
| P3 | `pre_bash_block_unsafe_merge.py:1286-1332` (`_git_actions`, shared), used at `3884`; `3789` (`_incoming_commit`) | The check does not run when the command holds any word the resolver does not read. The stated limit says "a command this resolver does not read (`bash -c`, ...)" but the examples hide how common the shapes are. With `sneaky` one commit past the verified commit (state `verified`), all pass, as on `main`: `git merge sneaky && echo done`, `git merge sneaky; echo done`, `echo hi; git merge sneaky`, `true && git merge sneaky`, `git pull . sneaky && true`, `git push origin sneaky:main && echo ok`, `git push origin sneaky:main \|\| true`; and a brace word: `git pull . sneaky^{commit}`, `git pull . sneaky@{0}`, `git push origin sneaky^{commit}:main`, `git push origin sneaky@{0}:main` (`git merge sneaky^{commit}` is refused by T341, as on `main`). `git merge ':/unv'` and `git pull . ':/unv'` (a commit-message search) also pass: `_incoming_commit` appends `^{commit}`, which turns the search into text that matches nothing, so it returns None. `git push origin sneaky:main && git status` is read and refused (a read-only git segment is allowed). | Name these in the limit list in `tracks.md` and the code comment (`&& echo`, a brace or `:/` word). For `:/text`, resolve the word first and peel the answer (`rev-parse --verify --quiet the word`, then `that sha^{commit}`). The shared reader is out of scope here. |
| P3 | code comment `3764-3768`, `tracks.md` (T389 paragraph) | The round 3 cost statement says "a branch that merged the default branch after the task's own merge into it". It is wider: any branch cut from main after a waiting task's `--no-ff` merge is refused as `chore/c:main` while that task's row is not Done (probe: verified code merged, `chore/c` cut after it, `git push origin chore/c:main` refused; `git merge chore/c` and then `git push origin main` pass, so the remedy is right). Also the limit list in `tracks.md` still omits "a merge commit that the verified commit itself holds" (it is in the code comment). | Reword: "a branch that holds the task's merge, however it got it". Add the merge-commit limit to `tracks.md`. |
| P3 | `pre_bash_block_unsafe_merge.py:3859` (`_current_branch(where) == main`) | Carried from round 3, unchanged by the response: a failed `git rev-parse --abbrev-ref HEAD` is not a refusal (AC 7 says any failed git read refuses); it only decides whether a `HEAD` word or a push with no refspec word names the default branch. Not in the limit list. | List it, or refuse. |
| P3 | `memory/decisions.md:3083`, `memory/MEMORY.md:335`, `tasks/TASK_REVIEW_T205.md:74` | Still stale ("merged ref is still not compared (T389)"). Supervisor-owned. | The memory pass at merge. |
| P3 | `tasks/TASK_GUIDE_T389.md` | Edge Case and Completion Checklist boxes unticked; Evidence row `verify` blank. Expected before Stage 5. | Tick at Stage 5. |

Round 3 findings, re-checked by hand:

| Round 3 finding | Round 4 state | Evidence |
|-----------------|---------------|----------|
| P2 AC 3 bypassed by naming the merged part as the pushed source | **Fixed.** | State: `sneaky` merged into main by `--no-ff` outside the gate. Refused (T389 line each): `push origin main`, `sneaky:main`, `HEAD^2:main`, `main^2:main`, `the full hash:main`, `the 8-character hash:main`, `+sneaky:main`, `refs/heads/sneaky:refs/heads/main`, `sneaky:heads/main`, `--atomic origin sneaky:main`, `pushme:main` (a second name at main's tip), `t1:main` (a tag), `origin/main:main` (a remote-tracking ref pointed at sneaky), `sneaky~0:main`, `HEAD:main`, `older:main` after the older part was merged; also an octopus (`chore/o` plus `sneaky`): `main`, `sneaky:main`, `main^3:main`; and a detached `HEAD:main` and `HEAD:refs/heads/main` from the sneaky worktree. `main`'s gate: allow for all. (15 forms in the first group.) Mutants "heads always default" and "non-own judged against default heads and line" are killed. |
| P2 prefilter soundness not pinned | **Fixed.** | Mutants "prefilter subset to intersection", "octopus boundary from first parent only", "always clears", "never clears", "last-parent walk", "first side only", "no `--topo-order`" all killed. |
| P2 nine verdict-changing mutants | **Fixed for the nine.** | Killed now: pull `+ref` not stripped, pull `ref:dst` not stripped, `line` ignored in the loose list, sides of the first task only, `len(words) < 1`, `HEAD` word without `on_main`, subset to intersection, octopus first-parent boundary. New survivors are in the P2 test-gap row. |
| P3 limit lists | **Partly fixed.** | `git branch -f`, `git update-ref`, `git reset` then a push are added to the comment and `tracks.md` (state `sneaky_merged`: `branch -f main sneaky && push origin main` passes, as on `main`, and is listed). A pushed ref the default branch already holds is judged now. The merge-commit limit is missing from `tracks.md` (P3 row). |
| P3 failed `_current_branch` read | **Not changed**, accepted by the response; listed again as P3. | |
| P3 stacked task whose lower branch is Done | **Stated, remedy works.** | Unchanged. |
| P3 stale memory lines, guide boxes | **Open, Supervisor-owned / expected.** | |

### Acceptance Criteria (real output)

| AC | Verdict | Check and output |
|----|---------|------------------|
| 1 | PASS | Verified T900 (pass at the tip `3754222e7143`), `sneaky` one commit past it: `git merge sneaky`, `git merge the hash`, `git pull . sneaky` each: `main` allows, branch refuses with `T900: sneaky brings in commits of the task, but it is not the code its verify pass is for (commit ...) (T389)`. `sneaky~0`, `sneaky^0`, `refs/heads/sneaky`, `+sneaky`, `sneaky:tmp` refused too. Gaps are P3 rows (a non-git word in the command, a brace word, a `:/text` word). |
| 2 | PASS | `git merge older`, `git merge the older hash`, `git pull . older`, `git push origin older:main`: refused (main: allow). |
| 3 | PASS | `git push origin main` after `older` or `sneaky` or an octopus was merged by a merge commit outside the gate: refused, and now also under another name (round 3 table above). Stated limit kept: a fast-forward made outside the gate, `branch -f main`, `update-ref`, `reset` then a push (all pass, as on `main`). Gap: glob refspecs (P3 row). |
| 4 | PASS, one narrow refusal | The verified code by name, hash, `pull .`, `push origin feat/t900-x:main`, with a report-only commit after the pass, and the push of main after merging it: all `same` as `main` (allow). Newly refused although legitimate: the fast-forward shape (P2 row 1), a branch cut from main after the task's merge pushed as `chore/c:main` (stated, P3 row), and a stacked waiting task whose lower branch is Done (stated). |
| 5 | PASS, same narrow refusal | `git merge chore/other`, `git pull . chore/other`, `git push origin chore/other:main`, `chore/b:main` with main ahead of the fork point: allow. |
| 6 | PASS | 1084 command shapes (merge, pull, push, `-C`, `cd`, `--no-pager`, `-c`, env prefix, `bash -c`, pipes, `;`, `&&`, subshell, `--squash`, `-s ours`, `--continue`, `--abort`, `+ref`, `refs/heads/ref`, `ref~0`, `ref^`, `@{0}`, hash, octopus, `fetch . x:tmp && merge tmp`, `branch tmp x && merge tmp`, `update-ref`, `branch -f`, push flags, `HEAD^2`, `main^2`, `main~1`, `main^2^`, `heads/main`, `--force-with-lease=main`, `-u`, `--all`, `--mirror`, `--dry-run`, `gh pr merge`) x 8 constructed states = 8672 events through both hooks: `WEAKER (main refuses, branch allows): []` in all 8 states, and `other_diff=[]` (no event differs in any line that does not end in `(T389)`). Newly refused per state: `verified` 267, `sneaky_merged` 195, `older_merged` 317, `verified_merged_then_sneaky` 108, `report_commit` 267, `octopus_merged` 195, `chore_after_verified_merge` 117, `sneaky_merged_then_chore` 231. |
| 7 | PASS, one carried gap | The refusal names the task, the ref and 12 characters of the verified commit. Forced failures with a `_git` stub: `merge-base` fails -> `cannot read `git merge-base` of c0fb7b8ccbe4 and 3754222e7143, so it cannot be compared with the verified code ... (T389)` for `pull . sneaky`, `push origin main`, `push origin sneaky:main`; `rev-parse` of the ref fails -> `cannot read sneaky, so it cannot be compared with the verified code of T900 (T389)`; `rev-list` fails -> `cannot read the default branch, so it cannot be compared ... (T389)` for both pushes. Gap: a failed `_current_branch` read (P3 row). |

### Security review (Risk High)

(a) **Does the branch hook ever allow what `main`'s hook refuses?** No. Differential: 8672 events, 0 weaker (AC 6 row). Read: the round 3 diff (`4316f3ec..eb972088`) is 12 lines of code. `own = bool(default) and tip == _incoming_commit(where, default[0])` adds one `rev-parse` (a failure raises `MergedRefUnread`, a refusal) and chooses the arguments of `_carries_unverified`. For `own` the arguments equal round 2's (`default`, no `line`). For a non-own source `heads` goes from the default branch to nothing and `line` (the first-parent commits of the default branch, all held by the default branch) is added: the exempt set shrinks, so the refusal set can only grow. The rest of the diff since round 2 is comments and docs. Verified by the mutants "non-own judged against default heads and line" and "heads never default", both killed. `merged_ref_blockers` still answers every exception with a refusal and resets `OFFLINE` in `finally`.

(b) **Can a waiting task's unverified commits reach the default branch under a name or form that still passes?** Judged and refused (T389 line, `main`: allow): the forms in the round 3 table above, plus a detached `HEAD`, a tag, a remote-tracking ref pointed at the unverified commit, an octopus's second and third parent, and `--all`, `--mirror`, `origin --all`. Still passing, none weaker than `main` and each in a limit class: a glob refspec (`refs/heads/*:refs/heads/*`, `:`, `'*:*'`; not named; P3); a command with a non-git word (`&& echo done`) or a brace word (`^{commit}`, `@{0}`) or a `:/text` word; a ref moved or made by an earlier write in the same command (`git switch sneaky && git push origin HEAD:main`, `git checkout sneaky && ...`, `git branch -f main sneaky && git push origin main`: all pass; named as a limit); a commit that reached the default branch's first-parent line with no merge commit (fast-forward, `branch -f`, `update-ref`, `reset`, rebase, cherry-pick, squash; named). The new rule does not widen any of these. A name pointing at the default branch's tip (`pushme:main`) is judged like the default branch itself, which is right: it holds exactly what main holds, and main's merge sides are still judged.

(c) **A legitimate push newly refused that is not stated?** Yes, one: the fast-forward shape (P2 row 1). Stated and acceptable: a branch cut from main after a waiting task's merge pushed under another name (`chore/c:main`), a stacked task whose lower branch is Done, a branch that holds the verified code plus its own commit. Probed and passing: `chore/b:main` before and after unrelated merges, with main ahead by two commits (the code is right; the test is missing, P2 row 2), `HEAD:main` and `main:main` after the merge, `main:main` from the task worktree.

(d) **Cost.** Unchanged by round 3 except one more `rev-parse` for each pushed source. Constructed repos, one waiting task, `git push origin main`: 100 merges 10 git calls 0.01 s; 400 merges 10 calls 0.04 s; worst case, 200 merges whose sides enter the verified history at one commit: 12 calls 0.02 s (`main`'s gate about 0.01 s). A real-size line: `git rev-list --topo-order --parents main --not main~1000` in this repo lists 2952 rows in under 0.01 s (the repo has 3891 commits, 325 first-parent merges). Each git read has the 5 s timeout of `_git` and falls to the "cannot read" refusal. No network: `OFFLINE_ENV` is set (killed mutant). No finding.

Other notes: arguments reach git as resolved hashes or as refs that do not start with `-` (`_merge_sources` skips dash words; `_default_push_sources` skips dash words and a source that starts with `-`). The user's ref name goes into the refusal text for the model, not to a shell. No finding.

### Mutations (scratch copy of `.claude/hooks`, `tests/cwd_guard.py` and `PROJECT_KANBAN.md` under `r4/mut/proj`; the worktree file was not touched)

68 mutants of the new block and its wiring (the 55 of round 3, one of them rewritten for the changed text, plus 13 of the round 3 `own` / `line` / `heads` code) and one control; `test_t389_merged_ref.py` (88 tests) run on each with `-x`, survivors also against `test_t205_verify_row_branch.py` and `test_merge_gate_t210.py`.

- Killed (50), among them: `merge-base` exit 128 read as "no shared commit"; `any` to `all` over the heads; heads ignored; line ignored in the loose list; no loose skip; exemption 3 removed (4 variants); cover removed; `any` to `all` in the cover; no `--topo-order`; prefilter "always clears", "never clears", subset to intersection, default of the side set emptied; last-parent walk; first side only; octopus boundary from the first parent only; failed reads not raised (2); push target names; `+` not stripped for a push; `--all`/`--mirror` dropped; `on_main` length test; `HEAD` word without `on_main`; default branch dropped from the heads; `HEAD` kept after a write; pull `+ref` and `ref:dst` not stripped; `--continue` off; `OFFLINE` not set; dedupe; first task only for sides; pushed tip not judged; sides not judged; sides judged against the default branch; source not passed to the side check; generic exception allowing; unread read allowing; `rc` of `_lines_of` ignored; round 3: `own` always true, `own` always false, `own` as an ancestor test, heads always the default branch, heads never the default branch, line never, line swapped, non-own judged against default heads and line.
- Survived, verdict change shown (3): `own` by the name word; `own` against `HEAD`; the first-parent line cut to the tip (P2 row 2; probe `test_mutverd.py`, real hook against the mutant on the same constructed repo: `pushme:main` after the merge: mutant refuse, real allow; `main:main` from the task worktree: mutant refuse, real allow; `chore/b:main` with main two ahead: mutant refuse, real allow).
- Survived, no verdict change found (8): rows not reversed, prefilter without `line`, prefilter with an empty first-parent set (these three only send more sides to the exact check: cost); `line` not passed to the exact side check (the prefilter holds the same exemption); `own` without the `bool(default)` guard (differs only when no default branch name resolves: refusal text instead of a pass); `line=line` for `own` (equivalent: `own` already holds every base through `heads`); the colon test of a push word and `words[1:]` for a pull (equivalent).
- Survived, verdict change possible, not built (7): `closed_out` forced True or False in the cover (2), the two `closed_out` flags in the committed-row note (2, one mutant each way), `passed[-1]` for `passed[0]`, `tasks` ignored in `_carries_unverified`, root commit on the pushed line (`while commit in parents` without the empty test: exception text instead of a pass).
- Control (no-op mutant): survived, as it must.

### Probes (summary)

| Probe | `main` | branch |
|-------|--------|--------|
| `sneaky` merged outside: `push origin main`, `sneaky:main`, `HEAD^2:main`, `main^2:main`, hash, `t1:main`, `origin/main:main`, `pushme:main` | allow | refused (T389), all |
| same state: `sneaky^{commit}:main`, `sneaky@{0}:main`, `sneaky:refs/heads/main:x`, `refs/heads/*:refs/heads/*`, `:`, `'*:*'` | allow | allow (P3 rows) |
| `sneaky` merged outside: `git switch sneaky && push origin HEAD:main`, `git branch -f main sneaky && push origin main` | allow | allow (named limits) |
| octopus (`chore/o`, `sneaky`) merged outside: `push origin main`, `sneaky:main`, `main^3:main` / `main^2:main` (`chore/o`), `chore/o:main` | allow | refused / refused / refused / allow / allow |
| verified code merged, then chore merged: `push origin HEAD:main`, `main:main`, `pushme:main`, `main` | allow | allow, all |
| T900 cut from m1, main fast-forwarded to a branch that merged main: `push origin main`, `HEAD:main`, `main:main`, `chore/d:main` | allow | **refused** (P2 row 1); the same with `--no-ff`: allow |
| verified code merged, `chore/c` cut after it: `push origin chore/c:main` / `merge chore/c` / `push origin main` after the merge | allow | refused (stated) / allow / allow |
| two stacked waiting tasks: `push feat/t901-y:main`, `push feat/t900-x:main`, `push origin main` after T901 merged | allow | allow, allow, allow |
| verified code with a report-only commit after the pass: `merge`, `pull .`, `push feat/t900-x:main`, then `push origin main` after the merge | allow | allow, all |
| `git merge sneaky && echo done`, `echo hi; git merge sneaky`, `pull . sneaky^{commit}`, `merge ':/unv'` | allow | allow (P3 row) |

### Commands run (all in constructed temp repos or read-only)

- Verification command: `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py` -> `171 passed in 7.99s`
- Related files: `test_merge_gate_guard.py test_stop_auto_mode_check.py test_t324_test_run_not_work.py` -> `1 failed, 280 passed in 13.00s` (the one failure is `test_t324 ... test_ac3_the_merge_gate_is_byte_identical_to_main`, by design on any branch that edits the gate; `main` has also moved since the fork). The full hook suite was not re-run in round 4.
- Differential run: `test_diff4.py`, 1084 shapes x 8 states, `8 passed in 275.83s`.
- Mutation run: `mut4.py` -> 47 killed, 19 survived (18 mutants and the control), 1 text not found (re-run as `mut_one.py`: killed), plus 2 more mutants in `mut_one.py` (both killed).

## Response to the independent review of `eb972088` (round 4, FAIL, P2 only)

| Finding | Action |
|---------|--------|
| P2 a legitimate `git push origin main` refused after the default branch was fast-forwarded to a branch that had merged it (the fork point is only a second parent) | Stated as the one legitimate push this refuses, in the code comment and in `tracks.md`, with the remedy (merge the waiting task's verified code first). Not fixed: telling it apart offline needs the remote's `main`, which the model can move locally. Test `test_r4_limit_main_fast_forwarded_past_the_tasks_fork_point` pins the refusal and that the remedy clears it. |
| P2 three surviving mutants of the round 3 code | Tests `test_r4_main_pushed_under_a_second_name_is_main`, `test_r4_main_pushed_from_another_checkout_is_main`, `test_r4_the_whole_first_parent_line_holds_a_pushed_branch`; each of the three mutants now fails 1 test. |
| P3 glob refspecs, a non-git word or a brace / `@{` word, a `:/text` ref; `tracks.md` lacks "a merge commit the verified commit holds" | Added to the limits in the code comment and in `tracks.md`. These are the Debate's "judged as before" class (decision 1). |
| P3 the round 3 cost wording | `tracks.md` and the code comment name the shape (a branch that merged the default branch after the task's merge, pushed as the default branch). |
| P3 a failed `_current_branch` read | Unchanged (round 3 response). |

Counts at this commit: `test_t389_merged_ref.py` `92 passed`; the mutation set (`mutate3.py`) 56 mutants, the same 3 survive (one check read twice; breaking both copies fails a test); the 3 round 4 mutants each fail 1 test. Verification command plus `test_merge_gate_guard.py`: `220 passed in 8.58s`.

## Independent review round 5 (2026-12-10, commit f0f84245)

**Verdict: FAIL (narrow, P2 only, tests only).** No P0 or P1, and no change to the hook is needed. The branch hook never allows what the merge-base copy of the hook refuses (AC 6: 0 of 18100 probed events weaker). I found no legitimate merge or push that is newly refused outside the stated limits (400 random histories, plus the hand-built shapes). All three round 4 findings are fixed or are a stated limit whose statement is true. One P2 stays open: "Every new condition has a test that fails without it" (the guide's own checklist line) is still not met. Of 71 new mutants, 18 survive; 6 of those change a verdict on a constructed repo (list below), 12 change cost or nothing. Add 5 small tests, then this is a PASS.

Method: read by hand (the Skill tool was not used). Reviewer: fresh context, repo only. Probes ran in constructed temp repos under the reviewer's scratch directory, built with the fixtures of `test_merge_gate_t210.py` and `test_t205_verify_row_branch.py` (and `git commit-tree` plus `git update-ref` for exact history shapes), driven through the hook's real `main()`, never in a checkout. Differential: the same event went through the merge-base copy (`git archive` of `fe9b4607`, `.claude/hooks`; `lib/` is the same as on the branch) and the branch copy. `main` has moved since the fork and changed 17 lines of the gate; I compared with the merge-base copy as asked. Scripts, copies and mutants: `/tmp/claude-1000/s/203214616127/scratchpad/r5`. No edit, merge, push, pull, rebase or commit in either checkout (`git status` of the worktree is clean; the main checkout shows only its earlier uncommitted files).

### Findings

| Severity | Where | Finding | Suggested action |
|----------|-------|---------|------------------|
| P2 | `test_t389_merged_ref.py` (whole file) against `pre_bash_block_unsafe_merge.py:3827-3828` (`closed_out` of the cover), `3898` (`heads`), `3872` (`on_main`, `len(words)`), `3909` (pull) | Test gap. These mutants survive all 92 tests of the new file and all 175 tests of the verification command, and each changes a verdict on a constructed repo. The real code is right in each. (1) `closed_out=False` in the cover: T900 verified with its board in the commit, a ref that is the verified commit plus the T410 close-out commit (row moved under Done, with the close-out note): real allows `git merge closeout`, `git pull . closeout`, `git push origin closeout:main`; the mutant refuses all three, so a legitimate merge of closed-out code would break (AC 4 and the T410 flow). (2) `closed_out=True` in the cover: the same ref for a pass of the user's own `/verify` (no close-out): real refuses (by design, `closed_out` is False for it), the mutant allows. (3) `heads = default` without `HEAD`: from the task's own worktree, `git merge older`, `git merge feat/t900-x~1`, `git pull . older` (commits that `HEAD` holds): real allows, the mutant refuses; every test runs in the main checkout, where `HEAD` is the default branch. (4) `on_main and` dropped: with an unverified side merged into main, `git push origin`, `git push`, `git push --atomic origin` from a checkout on another branch (a chore worktree): real allows (the push does not write main), the mutant refuses. (5) `len(words) < 3` for `len(words) < 2`: `git push origin chore/other` from the main checkout, same state: real allows, the mutant refuses. (6) pull `words[1:]` for `words[words.index(".") + 1:]`: `git pull -s ours -m sneaky . chore/other` (an option value that names a ref): real allows, the mutant refuses (contrived; the dot-index test exists only for options before the `.`). | Add: a closed-out ref merges for an auto pass and is refused for a user pass (build the board commit as in `closeout.py`); `git merge older` and `git pull . older` from `fx.wt`; `git push origin` and `git push --atomic origin` from a non-main worktree with an unverified side merged into main; `git push origin chore/other` from main in the same state. Item (6) is optional. |
| P3 | `pre_bash_block_unsafe_merge.py:3865` (`_current_branch(where) == main`) | Carried from rounds 3 and 4, still not in the limit list. AC 7 says a git read that fails refuses. A failed `git rev-parse --abbrev-ref HEAD` makes `on_main` False, so a `HEAD` word or a push with no refspec word is not judged, with no refusal. Narrow: git must answer every other read and fail only this one. | List it in the code comment and in `tracks.md`, or treat a failed (not detached) read as `MergedRefUnread`. |
| P3 | `docs/claude-md/tracks.md` (T389 paragraph, lines 580-596), against `pre_bash_block_unsafe_merge.py:3750-3752` | `tracks.md` says the verified code is "that commit, or later commits that change only the task's report". The code and its comment also let through the T410 close-out board row (`closed_out`), which I verified (`git merge closeout` allowed). The doc is one clause short. | Add "or its closed-out board row". |
| P3 | `pre_bash_block_unsafe_merge.py:3868` (`not source.startswith("-")`) | The guard that keeps a source such as `+-x` (after the `+` is stripped) from reaching `git rev-parse` as an option has no test. The mutant without it gives no verdict change (git fails on it and the source is skipped), so it is a hygiene gap only. | One test: `git push origin +-x:main` is read and allowed with no error. |
| P3 | `pre_bash_block_unsafe_merge.py:4265` (`passes[tid] = passed[0]`) | Carried from round 1: when one task has two branches that each have a pass, only the first pass is kept, so an unnamed merge of the second branch's verified code is judged against the first pass. Not re-probed this round (it needs two task branches with separate passes); it is not in the limit list. | Name it in the limit list, or keep every pass. |
| P3 | `memory/decisions.md:3083`, `memory/MEMORY.md:335`, `tasks/TASK_REVIEW_T205.md:74` | Still stale ("merged ref is still not compared (T389)"). Supervisor-owned. | The memory pass at merge. |
| P3 | `tasks/TASK_GUIDE_T389.md` | Edge Case and Completion Checklist boxes unticked; the Evidence row `verify` is blank. Expected before Stage 5. | Tick at Stage 5. |

### Round 4 findings, re-checked by hand

| Round 4 finding | Round 5 state | Evidence |
|-----------------|---------------|----------|
| P2 a legitimate `git push origin main` refused after the default branch was fast-forwarded to a branch that had merged it | **Stated limit; the statement is true and acceptable.** The comment (3770-3772) and `tracks.md` name the shape and the remedy. Test `test_r4_limit_main_fast_forwarded_past_the_tasks_fork_point` pins the refusal and that the remedy clears it (passes). My random histories (400 seeds, a waiting task cut from a random commit, then random merges, fast-forwards and branches that merged main; the commands are pushes of main, pushes of each branch as main, merges and pulls of each branch) give 96 refusals, all with a task fork commit that is not on main's first-parent line: 9 refusals in 3 seeds (the fork commit is an ancestor of main only as a second parent: this shape, or a task cut from a side branch that main merged by a merge commit, the stated "branch below a stacked waiting task"), and 87 where main does not hold the fork commit at all (a merge or push of the lower branch the task was cut from: the stated older-part rule). No refusal had the fork commit on the first-parent line. Acceptable for rule A: it costs one ordering rule (merge the task's verified code first), and it only adds refusals. | Probe `rnd.py` seeds 33, 282, 329; the tests |
| P2 three surviving mutants of the round 3 `own` / line code | **Fixed.** | Mutants "own by name word", "own against HEAD", "line cut to the tip", "own always true / false / ancestor", "heads always / never default", "line swapped / never" all killed in my set |
| P3 glob refspecs, a non-git word, a brace or `@{` word, a `:/text` ref; the merge-commit limit missing in `tracks.md` | **Stated; the statements are true.** | `git push origin 'refs/heads/*:refs/heads/*'`, `git push origin :`, `git pull . sneaky^{commit}`, `git pull . sneaky@{0}`, `git push origin sneaky^{commit}:main`, `git merge ':/unverified'` all allow (as on the merge-base copy). `git push origin main && echo ok` after an out-of-gate merge allows. For a merge, an unread command is refused as before by T341 (`git merge sneaky && echo done`: refused with the T341 line on both hooks), so the non-git word limit is only open for pushes and pulls |
| P3 the round 3 cost wording | **Fixed in the comment and `tracks.md`.** | The wording names the shape. |
| P3 failed `_current_branch` read | **Not changed**, carried (P3 row above). | |
| P3 stale memory lines, guide boxes | **Open, Supervisor-owned / expected.** | |

Judgement on the stated limits as the guide words rule A (a command that brings in a waiting task's commits passes only when it brings in that task's verified code): acceptable, with one remark for the owner. A command the resolver cannot read is "judged as before" by the Debate decision, and for merge and pull T341 already refuses it. The ref moves outside a merge (`git branch -f main sneaky`, `git update-ref`, `git reset --hard`, `git rebase`, cherry-pick) are the "no merge commit" class that the guide's Out of scope names for cherry-pick and squash. The remark: all of these still pass in my probes (`git branch -f main sneaky && git push origin main`: allow, as on the merge-base copy), so rule A guards the merge and push paths against a mistake; it is no barrier to a command written to avoid it.

### Acceptance Criteria (real output)

| AC | Verdict | Check and output |
|----|---------|------------------|
| 1 | PASS | Verified T900 (pass at the tip `02c79f1e45d7`), `sneaky` one commit past: `git merge sneaky`, `git merge the full hash`, `git pull . sneaky`: merge-base copy allows; branch refuses with `T900: sneaky brings in commits of the task, but it is not the code its verify pass is for (commit 02c79f1e45d7) — merge the verified code first, or run the auto verify on the code to merge (T389)`. The same refs in the other shapes of the differential run (flags, `-C`, `cd`, `--no-pager`, env prefix, quoting, `+ref`, `ref~0`, `refs/heads/ref`, an octopus) are refused alike. |
| 2 | PASS | `git merge older`, `git merge the older hash`, `git pull . older`, `git push origin older:main`: refused (merge-base copy: allow). |
| 3 | PASS with the stated limits | After `sneaky`, `older` or an octopus was merged by a merge commit outside the gate: `git push origin main` refused with `T900: 50790509ea26 (merged into main by fdc3ec77f4e6) brings in commits of the task ...`; `sneaky:main`, `older:main` refused too. Limit kept: a fast-forward outside the gate (`ff_sneaky` state: 0 events newly refused), `branch -f`, `update-ref`, `reset`, then a push (allow, as on the merge-base copy). |
| 4 | PASS, with the stated refusals | Verified code by hash, `git pull . feat/t900-x`, `git push origin feat/t900-x:main`, a report-only commit after the pass (state `report_commit`: `git push origin main` allow), a ref that is the verified commit plus the close-out board commit: all allow. Also allow in my hand-built legitimate states (two independent waiting tasks each merged then pushed; main merged into the task branch; ff of the verified code; chores merged before and after; tags and `--follow-tags` pushes; a branch that merged main). 400 random legitimate histories: refused only in the stated classes. |
| 5 | PASS | `git merge chore/other`, `git pull . chore/other`, `git push origin chore/other:main` allow; `chore/b:main` (a branch that merged main, with main ahead by two) allows; the same through the random histories. |
| 6 | PASS | 1810 command shapes (merge, pull, push with every flag form tried so far, `-C`, `cd`, `--no-pager`, `-c`, env prefix, `bash -c`, `eval`, substitutions, pipes, `;`, `&&`, `||`, `--squash`, `-s ours`, `--continue`, `--abort`, `+ref`, `refs/heads/ref`, `ref~0`, hash and 8-character hash, `HEAD^2`, `main^2`, octopus, `fetch . x:tmp && merge tmp`, `branch tmp x && merge tmp`, `update-ref`, `branch -f`, `--all`, `--mirror`, `--dry-run`, `gh pr merge`) x 10 states (`verified`, `sneaky_merged`, `older_merged`, `verified_merged_then_sneaky`, `verified_merged`, `octopus`, `ff_sneaky`, `report_commit`, `main_in_branch`, `stacked`) = 18100 events (shapes x 2 working directories) through both hooks: `WEAKER (main refuses, branch allows): []` in all 10 states. 1608 events newly refused (184, 222, 277, 96, 96, 204, 0, 161, 184, 184); each has a line that ends in `(T389)`, and no event differs in any other line. |
| 7 | PASS, one carried gap | The refusal names the task, the ref and 12 characters of the verified commit (AC 1 output). Forced failures with a `_git` stub: `merge-base` fails -> `cannot read `git merge-base` of ... and ..., so it cannot be compared with the verified code of T900 (T389)` for `git merge sneaky` and `git push origin sneaky:main`; `rev-parse` of the ref fails -> `cannot read sneaky, so it cannot be compared with the verified code of T900 (T389)`; the first-parent `rev-list` of the default branch fails -> `cannot read the default branch, so it cannot be compared ... (T389)`; the `--topo-order` `rev-list` fails -> `cannot read `git rev-list` of b7e29c983bfb, so it cannot be compared ... (T389)`. Gap: a failed `_current_branch` read (P3 row). |

### Edge Case Checklist (guide)

| Edge case | State |
|-----------|-------|
| A task branch stacked on another task's branch | Covered (`test_edge_two_stacked_waiting_tasks_each_merge_their_verified_code`, `test_p1_1_*`); my state `stacked`: 0 weaker; a lower branch below a waiting task is an older part (stated) |
| A merge of `main` into a task branch | Covered; my hand-built `L2` and the random histories: allow |
| An octopus merge | Covered; state `octopus`: `push origin main`, `sneaky:main` refused; every side judged |
| The task branch deleted after its merge and the row still Ready for Review | Covered by the uniform older-part rule; the remedy (merge the verified code first) works |
| A git read that fails refuses | Yes for every read the check makes except `_current_branch` (P3) |
| Every new condition has a test that fails without it | **Not met**: P2 row, 6 verdict-changing survivors |
| Stale references | `tracks.md` and the code comment are current except the P3 row; three stale lines in `memory/` and `TASK_REVIEW_T205.md` (Supervisor-owned) |

### Security review (Risk High)

(a) **Does the branch hook ever allow what the merge-base copy refuses?** No. Differential: 18100 events, 0 weaker, 10 states, and `other_diff=[]` (the only lines that differ end in `(T389)`). Read: the whole diff of the hook. The new check only appends to `blockers` (`_gate` adds one `elif passed:` branch and one `extend`); `has_filled_verify_row` and `committed_verify_row` add an out-parameter written after the old decision (`note()` returns `found` unchanged; `PASS_COMMIT` is the same pattern as `ROW_COMMIT`, and `USER_LINE` needs a 40-hex commit, so `.group()` cannot raise on a pass that the old code accepted; if it did, `committed_verify_row` returns False, which refuses). `merged_ref_blockers` answers every exception with a refusal and resets `OFFLINE` in `finally`. The round 4 diff (`eb972088..f0f84245`) has no logic change: 12 comment lines, `tracks.md`, 4 tests. `git diff` of the branch does not touch `.claude/settings.json`.

(b) **Does any form, outside the stated limits, bring a waiting task's unverified commits to the default branch and pass?** I found none. Refused (T389 line each, merge-base copy allows): name, hash (full and 8 characters), `pull .` (also with `--rebase`, `--no-edit`, `+ref`, `ref:dst`), `refs/heads/ref`, `ref~0`, a tag and an annotated tag, `FETCH_HEAD` after a separate `git fetch . sneaky`, an octopus, `--squash`, `--continue`; pushes `ref:main`, `+ref:main`, `ref:refs/heads/main`, `ref:heads/main`, a detached `HEAD:main`, `--atomic origin ref:main`, `-f`, `--force-with-lease`, `HEAD^2:main`, `main^2:main`, `pushme:main` (a second name at main's tip), `origin/main:main`, and `push origin main` after an out-of-gate merge commit (sneaky, older part or octopus), under 21 push flag forms (`--atomic`, `-o x`, `--follow-tags`, `--tags`, `--prune`, `--porcelain`, `--signed=if-asked`, `--push-option=x`, `--force-with-lease=main:abc`, `-f`, `--dry-run`, `-u`, `-q`, `--no-verify`, `--receive-pack=x`, `--no-thin`, `--force-if-includes`, `-n`, `--verbose` and the plain form; all 21 refused, merge-base copy allows); 300 random merge sequences on main (older, sneaky1, sneaky2, the verified code, chores in random order; 145 of them bad): the verdict matched the expected one in 299; the one mismatch is an older part merged first and then a task commit on top of it, a stated limit once the default branch holds the task's commits. Still passing, all in the stated limits (each judged as before, so none weaker than the merge-base copy): `git branch -f main sneaky && git push origin main`, `update-ref`, `reset --hard`, `rebase`, `cherry-pick`, `git merge ':/text'`, a brace word, a glob refspec, `git push origin :`, `git pull ./ sneaky` and a pull from a remote, `git push origin main && echo ok` (also `> file`, `|| echo`, `&`), a ref made by an earlier write in the same command (`git branch tmp sneaky && git merge tmp`, `git fetch . sneaky:tmp && git merge tmp`), a ref past the verified commit once the default branch holds the verified commit (`git merge sneaky` after `git merge feat/t900-x`), a task already in Done. `git push origin sneaky:HEAD` writes a remote branch named HEAD, not main (checked in a local bare repository with Python subprocess), so it is no bypass.

(c) **Is any legitimate merge or push newly refused, outside the stated limits?** None found. Differential states, the hand-built legitimate states and 400 random histories (one waiting task; every ref a legitimate branch): the only refusals (96) have a task fork commit that is not on main's first-parent line, the stated shapes (the fast-forward shape and a branch below a stacked waiting task; see the round 4 recheck table). A push of a rewound ref (`git push origin older:main` after the verified code is merged) is also refused; that is a non-fast-forward push and is not a legitimate case.

(d) **Cost.** Constant for a push of the default branch. Constructed repo, one waiting task, `git push origin main`: 50 merges on the first-parent line `0.03 s`, 400 merges `0.05 s`, 24 git calls in both (12 `rev-parse`, 3 `rev-list`, 2 `merge-base`, 4 `config`, 1 `diff`, 1 `for-each-ref`; the merge-base copy `0.02 s`). A merge or pull: 1 `rev-parse` and 1 or 2 `merge-base` per ref and waiting task. No network access: `OFFLINE` is set (a mutant that does not set it is killed). No finding.

Other notes: arguments reach git as a resolved hash, or as a ref that does not start with `-` (`_merge_sources` and `_default_push_sources` skip dash words); the user's ref name goes into the refusal text for the model, not to a shell. No finding.

### Mutations (scratch copy of `.claude/hooks`, `tests/cwd_guard.py` and `PROJECT_KANBAN.md`; the worktree file was not touched)

71 mutants of the T389 block and its wiring (`mut.py`, one text replacement each, run with `test_t389_merged_ref.py`, `-x`; a survivor is also run on the other two files of the verification command). 53 killed (one only by `test_t205_verify_row_branch.py` or `test_merge_gate_t210.py`), 18 survived. I ran no no-op control mutant. As a check of my random comparator (`rnd3.py`) I ran the known-unsound mutant "subset test changed to an intersection" through it: 1 verdict difference in 1136 commands, so the comparator can see a verdict change but is weak for rare shapes.

- Killed (53), among them: `merge-base` exit 128 read as no shared commit; a failed `merge-base` ignored; `any` to `all` over the heads; exemption 3 removed (4 variants); cover removed, `any` to `all`; no `--topo-order`; "intersect" prefilter; `rev-list` exit code ignored; last-parent walk; first side only; first merge only; `+` not stripped for a push; `src:main` read off; `HEAD` kept after a write; the default branch dropped from the heads; `--continue` off; pull `+ref` and `ref:dst` not stripped; first ref only; `own` always true, always false, against `HEAD`, by name, as an ancestor test; heads always or never the default branch; line swapped, never, cut to the tip; the pushed ref not judged; sides not judged; generic exception allowing; unread read allowing; `OFFLINE` not set; `--all` and `--mirror` dropped.
- Survived, verdict change shown on a constructed repo (6, the P2 row): `closed_out` False in the cover; `closed_out` True in the cover; `HEAD` dropped from the heads; `on_main` dropped; `len(words) < 3`; pull `words[1:]`.
- Survived, no verdict change found (12): `tasks` argument ignored; sides rows not reversed; prefilter without `line`; prefilter without the first parent's boundary; sides read without `line`; the exact side check without `line`; the exact side check judging every task; `line` for a pushed default branch itself; dedupe of the result off (only repeats a line); the `source.startswith("-")` guard of a push word (`git push origin +-x:main` and `+--version:main`: the real code skips the source, the mutant passes it to `git rev-parse`, which fails and is skipped too, so no verdict changes; but no test pins this argument-injection guard, P3); `heads/` dropped from the push names (equivalent: `_push_default_sources` reads `heads/main` too; `git push origin heads/main` is still refused); `passed[-1]` for `passed[0]` (only with two branches of one task; not constructed). For 8 of these (the `tasks` argument, the row order, the two prefilter changes, the sides read and the exact side check without `line`, every task judged for a side, `line` for the default branch itself) I ran 60 random histories each (1136 commands each, two waiting tasks, out-of-gate merges of older, sneaky and verified-code branches onto random branches) through the real hook and the mutant: 0 verdict differences. The reasoning that they are cost-only is the round 3 and round 4 argument; I did not find a counter-example.

### Probes (summary)

| Probe | Merge-base copy | Branch |
|-------|-----------------|--------|
| `git merge sneaky`, `merge hash`, `pull . sneaky`, `merge older`, `pull . older`, `push origin older:main`, `push origin sneaky:main` (verified T900) | allow | refused (T389) |
| `git merge chore/other`, `git merge hash-of-verified`, `git pull . feat/t900-x`, `git push origin feat/t900-x:main` | allow | allow |
| `sneaky` merged outside: `push origin main`, `sneaky:main`, `older:main` | allow | refused |
| older part merged outside: `push origin main` | allow | refused |
| octopus (`chore/other`, `sneaky`) merged outside: `push origin main` | allow | refused |
| closed-out ref (verified commit plus the close-out board commit), auto pass: `merge`, `pull .`, `push closeout:main` | allow | allow |
| same ref, pass of the user's own `/verify`: `merge closeout` | allow | refused (by design) |
| from the task worktree: `git merge older`, `git merge feat/t900-x~1`, `git pull . older` | allow | allow |
| `sneaky` merged outside, from a chore worktree: `git push origin`, `git push`, `git push --atomic origin` | allow | allow |
| same state, from main: `git push origin chore/other`, `git push origin sneaky` | allow | allow |
| `sneaky` merged outside: `push origin main && echo ok`, `main > file`, glob refspec, `push origin :`, `sneaky^{commit}:main`, `sneaky@{0}:main` | allow | allow (stated limits) |
| `branch -f main sneaky && push origin main`, `update-ref ...`, `reset --hard sneaky`, `rebase`, `cherry-pick` | allow | allow (stated limits) |
| `git merge sneaky` after the verified code is merged | allow | allow (stated limit); `git push origin sneaky:main` refused |
| `git merge sneaky && echo done` (verified) | refused by T341 | refused by T341, same line |
| `git merge FETCH_HEAD` after `git fetch . sneaky` (separate command), tag and annotated tag | allow | refused |
| task cut from a commit that main holds only as a second parent (random seeds 33, 282, 329; the round 4 shape): `push origin main` | allow | refused (stated limit); allow after the verified code is merged (test) |
| two independent waiting tasks, each merged in turn, then `push origin main` | allow | allow |
| constructed repo, 400 merges on the line, `push origin main` | allow, 0.02 s | allow, 0.05 s, 24 git calls |

### Commands run (all in constructed temp repos or read-only)

- Verification command: `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py` -> `175 passed in 8.22s`
- Full hook suite in the worktree: `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests` -> `3 failed, 6916 passed, 7 skipped, 704 subtests passed in 423.30s (0:07:03)`. The 3: `test_agent_guide_dedup.py ... [AGENTS.md-ea6ed03e]` and `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (both fail in the main checkout too: `2 failed, 73 passed` for those two files), and `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` (by design on any branch that edits the gate). No branch-only failure besides that one.
- Differential run: `diff.py`, 1810 shapes x 10 states, 18100 events, `WEAKER=[]` in all 10 states, 1608 newly refused, `odd=[]`.
- Random legitimate histories: `rnd.py 0 400` (one waiting task): refusals only where the fork commit is not on main's first-parent line. Random out-of-gate merge sequences: `rnd2.py 0 300`: 299 of 300 as expected, 1 stated limit. Random mutant comparator: `rnd3.py`, 60 seeds per mutant.
- Mutation run: `mut.py`: 53 killed, 18 survived.

## Response to the independent review of `f0f84245` (round 5, FAIL, tests only)

| Finding | Action |
|---------|--------|
| P2 six verdict-changing mutants survive | Tests added: `test_r5_the_cover_reads_the_passes_own_close_out_rule` (2 cases: the hook pass's close-out rule and the user pass's rule reach `same_code`), `test_r5_head_holds_what_the_task_branch_already_has` (merge and local pull from the task's worktree), `test_r5_a_push_with_no_refspec_judges_main_only_from_main` (3 forms), `test_r5_a_push_that_names_another_branch_from_main_does_not_judge_main`. Mutants 1-5 each fail a test now (`closed_out` forced False: 1 failed; forced True: 1 failed; `HEAD` dropped: 1 failed; `on_main` dropped: 3 failed; `len(words) < 3`: 1 failed). Mutant 6 (pull `words[1:]` with an option value `-m sneaky`) is not pinned: contrived, and a `.` word that is not a ref resolves to nothing. |
| P3 failed `_current_branch` read; `passed[0]` with two pass rows | Added to the limits in the code comment and in `tracks.md`. |
| P3 `tracks.md` omits the closed-out board row | Added. |
| P3 `not source.startswith("-")` has no test | Not pinned: its mutant changes no verdict (`rev-parse` of such a word resolves to nothing). |
| P3 stale memory lines and `TASK_REVIEW_T205.md:74` | For the memory pass at merge. |

`test_t389_merged_ref.py`: `99 passed`.

## Independent review round 6 (2026-12-10, commit effba7d0)

**Verdict: PASS.** No P0, P1 or P2 finding. The round 5 diff `f0f84245..effba7d0` changes no code line of the hook. It adds 7 tests (`test_t389_merged_ref.py`: 99 tests now, 92 before) and two limit sentences (comment and `tracks.md`). All 5 round 5 P2 mutants now fail a test.

Method: read by hand, repo only, narrow scope as asked. Mutants ran on a scratch copy of `.claude/hooks` (plus `PROJECT_KANBAN.md` and `tests/cwd_guard.py`) under `/tmp/claude-1000/s/203214616127/scratchpad/r6`; the worktree file was not touched. No edit of code, test or doc (except this file), no commit, merge, push, pull or rebase.

### Findings

| Severity | Where | Finding | Suggested action |
|----------|-------|---------|------------------|
| P3 | `test_t389_merged_ref.py:681-692` (`test_r5_the_cover_reads_the_passes_own_close_out_rule`) | The test replaces `same_code` with a stub and calls the private `_carries_unverified`. It pins the argument that the cover hands over, not a merge of a real closed-out ref. It kills both `closed_out` mutants, but it is coupled to the call shape. | None needed. Optional: one end-to-end test with a real close-out board commit. |
| P3 | `pre_bash_block_unsafe_merge.py:3930` area (pull `words[1:]` mutant, round 5 item 6) | Still survives (99 passed). Contrived (an option value that names a ref, `git pull -s ours -m sneaky . chore/other`). The round 5 report called it optional. | None. |
| P3 | `pre_bash_block_unsafe_merge.py` (`not source.startswith("-")` of the push source) | Still no test; no verdict change (hygiene only, as the response to round 5 says). | None. |
| P3 | `memory/decisions.md:3083`, `memory/MEMORY.md:335`, `tasks/TASK_REVIEW_T205.md:74`; guide boxes; Evidence row `verify` | Stale or unticked until the memory pass and Stage 5. Supervisor-owned. | At merge. |

### Checks

1. **Diff has no hook code change: yes.** `git diff f0f84245 effba7d0 -- .claude/hooks/pre_bash_block_unsafe_merge.py` shows 4 changed lines in 1 hunk (3776-3779), all comment lines (a filter for lines that do not start with `#` printed nothing). `effba7d0` is an ancestor of the worktree HEAD (9ffbf060). `git diff effba7d0 HEAD` of the code, docs and tests shows no later change, and the worktree is clean.
2. **Round 5 mutants 1-5: all killed.** Each applied once to a scratch copy; control (no change): `99 passed`.
   - 1 `closed_out=False` in the cover: 1 failed, `test_r5_the_cover_reads_the_passes_own_close_out_rule[True]`.
   - 2 `closed_out=True` in the cover: 1 failed, `...close_out_rule[False]`.
   - 3 `heads = default` without `HEAD`: 1 failed, `test_r5_head_holds_what_the_task_branch_already_has`.
   - 4 `on_main and` dropped: 1 failed, `test_r5_a_push_with_no_refspec_judges_main_only_from_main[git push origin]`.
   - 5 `len(words) < 3` for `< 2`: 1 failed, `test_r5_a_push_that_names_another_branch_from_main_does_not_judge_main`.
   - 6 (optional) pull `words[1:]`: survives, `99 passed` (P3 row).
3. **New limit sentences are true.** (a) "a second pass row of the same task (the first one read counts)": `passes[tid] = passed[0]` (`pre_bash_block_unsafe_merge.py:4267`), so only the first pass row read is kept. (b) "a checked-out branch git cannot name (a plain `HEAD` word or a push with no refspec word then judges no default branch)": `_current_branch` (1171-1177) returns None when HEAD is detached, not a repo, or git failed; `on_main` is then False, and `HEAD` words and the no-refspec rule are guarded by `on_main` (3872-3881). This also covers the round 5 failed-read P3. (c) `tracks.md` "(and, for the hook's own pass, the board row that the close-out moved)": the hook's pass reads `closed_out=True` (`covers` default, line 594) and the user's `/verify` and minimal-log passes read `False` (619, 630), as the tests now pin.
4. **Verification command** (`python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py`): `182 passed in 8.58s`.
5. **Code review of the round 5 diff: clean.** Tests use the existing fixtures (`verified_task`, `one_past`, `pass_row`, `merged_outside_the_gate`, `refused_for_t900`); `older_part_on_main` is a helper with one clear job; parametrized cases cover the three no-refspec push forms; the monkeypatch is function-scoped and restored by `monkeypatch`. **Security review: no finding.** Comment, doc and test lines only; no change to what the hook allows or refuses, no new input path, no secret, no network call.

## Independent review round 7 (2026-12-11, commit 1102c183, merge of `main` into the branch)

**Verdict: PASS.** No P0, P1 or P2 finding. The commit is a merge of `main` (`0c98d472`) into `08f2651a`. Its combined diff touches only `merge_gate_guard.py` (the allowlist comment block and tuple). The merge kept both sides.

Method: repo only, in the worktree `wt-t389`. No code, test or doc edit except this section; no merge, pull, push, `/verify`, board or memory edit. The one uncommitted line of this file (the `verify` row written by the auto verify hook) is unchanged.

### Findings

| Severity | Where | Finding | Suggested action |
|----------|-------|---------|------------------|
| P3 | `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` | Fails on this branch (the gate differs from `main` by rule A), passes in the main checkout. The same as in the Evidence row: it passes after the merge, as for T400 and T401. | None; Supervisor to expect it until the merge. |
| P3 | Evidence row `Full smoke suite` | Counts are from `eb972088`. Round 7 run is below (`3 failed, 6924 passed`, the same 3 names minus the 4th, which is in `tests/`, not `.claude/hooks/tests`). | None. |

### Checks

1. **Merge kept both sides: yes.**
   - `merge_gate_guard.py:188-195`: the `#   T408 —` and the `#   T389 —` rule comments both stand, each with its owner sign-off. `AUTHORISED_TASKS` ends `"T410", "T408", "T389")`.
   - `test_merge_gate_guard.py`: the pin ends `"T400", "T410", "T408", "T389")`, with both `# T408 added` and `# T389 added` comments; the test also checks that every listed task has a `#   Txxx —` entry in the guard file.
   - `pre_bash_block_unsafe_merge.py`: `git diff effba7d0 1102c183` on the hook is 17 changed lines, exactly main's T408 hunk (`if mode != "local":` block, the `unusable` reason text at ~4135-4150). `git diff main...1102c183` on the hook removes only the lines that T389 itself changes (`passed` parameter of `has_filled_verify_row` and `committed_verify_row`, the `passed` argument of the two calls in `_gate`); no T408 line is removed. T389's `merged_ref_blockers` block (3731-3950) and its wiring in `_gate` (`passes[tid] = passed[0]`, `blockers.extend(merged_ref_blockers(...))`) are intact. The rule A code is unchanged from the round 6 PASS commit `effba7d0`, apart from main's T408 hunk.
   - `tests/test_board_untrack_kanban.py` (T408's tests, from main) is in the tree: with `test_merge_gate_guard.py`, `85 passed`.
2. **Verification command** (`python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py`): `182 passed in 9.15s`.
3. **Full hook suite** (`python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests`): `3 failed, 6924 passed, 7 skipped, 704 subtests passed in 382.47s (0:06:22)`. The 3: `test_agent_guide_dedup.py::...[AGENTS.md-ea6ed03e]` and `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (both fail in the main checkout too: `2 failed, 222 passed` for those files plus `test_t324_test_run_not_work.py`), and `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` (passes in the main checkout; fails on any branch that edits the gate, as recorded above). None comes from T389 or T408.
4. **Code review of the merge range: clean.** The T389 code is the code of 6 earlier rounds; this round adds only the T408 hunk, which `main` already reviewed (T408 round 2 PASS). The two hunks touch different places of `_gate`'s neighbourhood (T408: the missing-board branch, T389: the Ready for Review loop and the blockers list) and do not overlap.
5. **Security review: no finding.** Rule A only adds refusals (AC 6). T408 widens a block (`mode != "local"`): a missing board in mode `unusable` now blocks, the safe side. The merge loosens no gate and adds no `allow`; `.claude/settings.json` is not in the diff.

### Round 7 addendum: `code-review` and `security-review` (2026-12-11, same commit 1102c183)

The coordinator asked for both skills at Risk High. The first report said they were not invoked. This session has no `Skill` tool (`Error: No such tool available: Skill`), so neither skill ran as a skill. Instead I followed the written workflow by hand: `skills/code-review/SKILL.md` (Phases 0 to 3, the stale-reference sweep) and `skills/code-review/references/security-reviewer.md` (the rules the `security-review` findings use). `security-review` is built in and has no definition file in the repo, so its own procedure was not available. If the Supervisor needs the skills run as skills, a session with the `Skill` tool must do it.

**Phase 0 scope** (`main...1102c183`): `pre_bash_block_unsafe_merge.py`, `merge_gate_guard.py`, `test_merge_gate_guard.py`, `test_merge_gate_t210.py`, `test_t389_merged_ref.py`, `docs/claude-md/tracks.md`, `tasks/TASK_REVIEW_T389.md`. Callers of the new code: `_gate` only (`merged_ref_blockers`); the changed `has_filled_verify_row` and `committed_verify_row` have their other callers unchanged, because `passed` defaults to `None`.
- `lane_check.py`: `lane: C2, 6 files, 1032 lines, EXCEEDS (lines 1032 > 500); unpredicted: .claude/hooks/tests/test_merge_gate_guard.py, .claude/hooks/tests/test_merge_gate_t210.py`. Warn-only. The task is Risk High and 6 review rounds long; the two unpredicted files are the allowlist pin and the t210 pin that rule A had to change. Raised to the Supervisor, not a finding.
- Phase 0.5: `Entry point` is `main` of `pre_bash_block_unsafe_merge.py`; the hook has `main` (grep count 1) and `_gate` calls the new check. Reachable.
- Stale-reference sweep: the old sentence "does not compare the merged ref" is gone from `docs/claude-md/tracks.md`. Remaining hits: `tasks/TASK_REVIEW_T205.md:74` (P3, already in round 6 for the memory pass) and the guide's own `Files to Change` row.

**code-review findings** (always-on personas: correctness, testing, maintainability, standards; over-engineering and adversarial also applied, because the diff adds functions and has more than 50 changed lines):

| Severity | File | Finding | Confidence | Action |
|----------|------|---------|-----------|--------|
| P0 | none | None. | | |
| P1 | none | None. | | |
| P2 | none | None. The merge adds only the T408 hunk (already reviewed on `main`) to code that round 6 passed. | | |
| P3 | `tasks/TASK_REVIEW_T205.md:74` | Stale sentence "The gate does not compare the merged ref with the verified commit (T389)." | 100 | Memory pass at merge (Supervisor). |
| P3 | `.claude/hooks/tests/test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` | Fails on this branch, passes on `main`. Known for every branch that edits the gate. | 100 | None before the merge. |

Needs validation: none.

**security-review findings** (rules of `security-reviewer.md`; boundary: the text of a Bash command an agent writes, and branch or ref names in it, reach the hook):
- Tool-argument sink: every git call goes through `_git`, which runs `subprocess.run(["git", "-C", directory, *args])` with a list and no shell (`pre_bash_block_unsafe_merge.py:1161-1168`). A ref word cannot start a second command. `rev-parse --verify --quiet <word>^{commit}` takes the word only after the `--verify` flags; `merge-base` and `rev-list` take commit hashes that `rev-parse` already resolved. No path is written, no file opened from a ref word.
- Fail direction: a git read that fails raises `MergedRefUnread` and the check returns a block line; any other exception also blocks. A command the check cannot read is judged as before, which is the stated limit and the Debate decision of 2026-12-10 (marked for the user's review in the guide). It only adds refusals (AC 6), and the probe in round 5 found 0 of 18100 events weaker than before.
- T408 hunk: a missing `PROJECT_KANBAN.md` now blocks in every board mode but `local`. It tightens the gate and loosens nothing.
- `.claude/settings.json` is not in the diff; no permission change, no new `allow`.
- Result: no confirmed finding, no `needs_validation` lead. The stated limits (cherry-pick, squash, `git branch -f`, a command with a word that is not git) are known, listed in the code comment and in `tracks.md`, and judged as before; each needs a prior foothold, so they are hardening notes, not findings.

**Verdict after both reviews: PASS.** No P0, P1 or P2 finding from `code-review`, none from the security rules; the two P3 rows need no action before the merge.

## Review round 8 (merge of upgrading)

Reviewer: T389, fresh context, on commit 8f3b68b464826e5eab1264b5f04ebf081b46dfd6

**Verdict: FAIL (narrow, one P1, one test file only).** The merge itself is clean: rule A is unchanged, no T413 or T414 check is lost, and all the named tests pass. The one finding is in the new commit `8f3b68b4`: the T389 path leave in `test_ac6` names the whole folder `.claude/hooks/tests/` (126 files), and T389 changed 4 of them. For the other 122 files `test_ac6` is weaker than on `c5b6e327`. The fix is one tuple and one assert; no hook line changes.

Scope: `git diff e0036e47 8f3b68b4`, `git diff c5b6e327 8f3b68b4`, the merge commit `f9c6eed9` (parents `e0036e47`, `c5b6e327`; merge base `0c98d472`), and `8f3b68b4`. Startup reads: `PROJECT_SPEC.md`, `tasks/TASK_GUIDE_T389.md`, `agents/reviewer.md`, `tasks/TASK_REVIEW_T389.md` (rounds 1-7). No code or test was edited; the mutation checks ran in memory from a scratch script.

### Findings

#### P0 — Must Fix

None.

#### P1 — Should Fix

| ID | File | Line | Finding | Confidence | Action |
|---|---|---|---|---|---|
| R8-1 | `tests/test_t356_middle_track.py` | 107-112 (the leave), 122-129 (its test) | The leave is wider than T389's work, so it weakens `test_ac6` against parent `c5b6e327`. `OWNER_ALLOWED_HOOK_PATHS["T389"]` holds the folder prefix `.claude/hooks/tests/`. That folder holds 126 files at `8f3b68b4`. T389's own commits (`0c98d472..e0036e47`) changed 4 of them: `merge_gate_guard.py`, `test_merge_gate_guard.py`, `test_merge_gate_t210.py`, `test_t389_merged_ref.py`. On `c5b6e327` a commit that names T389 and changes any other file there fails `test_ac6`; on `8f3b68b4` it passes. Examples that now pass: `test_locked_oracle.py`, `test_t378_guard_gaps.py`, `test_merge_gate_push_scope.py`, `conftest.py` (`_allowed_tasks` returns `['T413', 'T414', 'T415', 'T389']` for each). These files are the checks on the other hooks, so a later commit that names T389 can weaken one of them unseen by this test. The owner rule is "No check may be removed or weakened". The owner's leave names one file, the gate; the 4 test files follow from the guide's `Files to Change` and from the guard (the gate cannot change unless `AUTHORISED_TASKS` names T389). Nothing gives T389 the other 122. The folder prefix is also not needed: mutant M4 below (the gate file plus the 4 named files) passes both tests on this tree. And the new test does not pin the width: it has no case for another file under `.claude/hooks/tests/`, so M4 and the committed leave are the same to it. This is the same kind of finding as T413 round 3 R3-1 (a leave wider than the work, against the owner rule, P1). For every other ticket and for every hook or settings file outside that folder the rule is the same as on `c5b6e327` (see check 2). | 100 | Replace `".claude/hooks/tests/"` with the 4 file names. In `test_ac6_a_path_leave_covers_only_its_paths` add one file of that folder that T389 did not change (for example `.claude/hooks/tests/test_locked_oracle.py`) to the `not in` list, so the folder prefix fails the test. Correct the comment "its tests sit under `.claude/hooks/tests/`". Not applied by the reviewer (the spawn prompt says edit no code or test). |

#### P2 — Recommended

None.

#### P3 — Optional

| ID | File | Line | Finding | Confidence | Action |
|---|---|---|---|---|---|
| R8-2 | `tasks/TASK_GUIDE_T389.md` | 7-8, 20 | The guide names `common-infrastructure` and `agents/common-infrastructure.md`. T414 removed that file (`agents/` now holds `implementer.md` and `reviewer.md`). The guide is a record made once at Stage 2, and no named test fails on it. | 100 | None before the merge. The Supervisor may note it in the task's close-out. |
| R8-3 | `tests/test_t356_middle_track.py` | 115-119 | A leave stays for good: after T389 is merged, any later branch whose commit subject names T389 may change the leave paths. The same is true of T413-T415 for every file, by T414's rule on `c5b6e327`, so this is not new. With R8-1 fixed the T389 part is 5 files. | 75 | After T415: decide whether the leaves stay (the same follow-up as T413 round 2 F9). |

#### Needs validation

None.

### The four checks of the spawn prompt

1. **The merge did not weaken rule A or a T413/T414 check.** Holds.
   - The gate file at `8f3b68b4` differs from T389's tip `e0036e47` by one line: T414's hint text (`subagent_type: "reviewer"`, was `"qa-expert"`, `.claude/hooks/pre_bash_block_unsafe_merge.py:3118`). `git diff e0036e47 8f3b68b4 --stat -- <gate>`: `1 file changed, 1 insertion(+), 1 deletion(-)`.
   - T389's change to the gate is the same before and after the merge: the `+`/`-` lines of `git diff 0c98d472 e0036e47 -- <gate>` and of `git diff c5b6e327 8f3b68b4 -- <gate>` are byte-identical (269 lines each, `cmp`: identical). The same holds for `docs/claude-md/tracks.md`, `test_merge_gate_t210.py` and `test_t389_merged_ref.py`.
   - `git diff --name-only c5b6e327 8f3b68b4` lists 8 files, all T389's: the gate, `merge_gate_guard.py`, `test_merge_gate_guard.py`, `test_merge_gate_t210.py`, `test_t389_merged_ref.py`, `docs/claude-md/tracks.md`, `tasks/TASK_REVIEW_T389.md`, `tests/test_t356_middle_track.py`. So every other file of `upgrading` (T413's `interrupt_trace.py` and `settings.json` entry, T414's `JUDGES` rename in `pre_tool_locked_oracle.py`, T378's sensitive-path hook, all their tests) is in the merged tree unchanged.
   - The two hand-resolved files keep both sides: `AUTHORISED_TASKS` ends `"T408", "T389", "T414"` in `merge_gate_guard.py:200-203` and in `test_merge_gate_guard.py:141-145`; both comment entries (`#   T389 —`, `#   T414 —`) are there. No conflict marker in `.claude`, `docs/claude-md` or `tests`.
2. **The path leave in `test_ac6`.** Partly holds; R8-1 is the part that does not.
   - Not weaker for any other ticket: `_allowed_tasks(rel)` returns `OWNER_ALLOWED_HOOK_TASKS` plus the leave's ticket only when `rel` is a leave path. For a path outside the leave the regex is the one on `c5b6e327` (`_allowed_tasks(".claude/hooks/stop_review_reminder.py") == ["T413", "T414", "T415"]`, asserted at `:129`).
   - Not weaker for hook files outside the folder, or for the settings files: the match is exact (`rel == p`) or a prefix only for a path that ends in `/`. `.claude/hooks/pre_bash_block_unsafe_merge.py.bak`, `.claude/hooks/lib/verify_record.py`, `.claude/settings.json` and `.claude/settings.local.json` get no T389.
   - The fail-closed parts are unchanged (`:135-136`: a failed `git log` or no commit returns False).
   - The leave is needed: with no leave (M2) `test_ac6_no_hook_or_settings_change` fails on the 5 files T389 changed. With the gate file only (M3) it fails on the 4 test files.
   - The Supervisor's mutation check is confirmed: widening the leave to every hook path (M1, M1b) fails the new test.
   - Weaker for 122 files of `.claude/hooks/tests/`: R8-1.
   - Every commit on a changed hook or settings file since the fork point `5cd45e3f` names T413-T415 or T389, and each T389 commit touches a leave path only (table below, column "name neither" is 0 for all 17 files).
3. **Tests.** All pass (output below): the 7 named files, 276 passed; 14 more gate and hook test files that I judged affected (companion rows, evidence, my tasks, push scope, T095, T211, T320, T341 x2, T380, T400, T410, locked oracle, T378), 937 passed with 140 subtests. I did not run the full suite: the Supervisor's run was in progress in the same worktree.
4. **Semantic conflict between rule A and T413/T414.** None found.
   - T414 changed one string of the gate, the reviewer-spawn hint. Rule A does not read it. No T389 file names `qa-expert`, `common-infrastructure` or another removed role (`grep` over the gate, `test_t389_merged_ref.py`, `test_merge_gate_t210.py`, `test_t205_verify_row_branch.py`: no hit).
   - T341's reviewer check reads the spawn `description` (`Reviewer: <ID>`), not the agent type, so the rename to `reviewer` does not change which record counts. Its tests pass on the merged tree.
   - T413's `Interrupt` record has the constant tool name `Interrupt`; the gate does not read it. Its `settings.json` entry adds a hook event and changes no `PreToolUse` entry, so the gate still runs first on every Bash call.
   - T414's other hook edits are a default string (`post_write_register_task.py:66`), a docstring (`post_agent_move_to_review.py:29`) and `JUDGES` (`pre_tool_locked_oracle.py:52`). None is read by `merged_ref_blockers`.
   - `docs/claude-md/tracks.md`: T389's paragraph (`:578-599`) and T378's sentence (`:839-840`) are in different sections; both are whole.

### Security review

The `security-review` skill was invoked. As in rounds before, it scoped itself to the main checkout's diff against the remote (other tasks' files), so I applied its method and false-positive filters to `e0036e47..8f3b68b4` and `c5b6e327..8f3b68b4` by hand. **No finding at or above its confidence bar.** The merged gate is T389's reviewed code plus one message string; the merge adds no new path from command text to an `allow`. Rule A still only adds refusals (`merge_gate_guard.py:191-196`; rounds 1-6 probed AC 6, 0 events weaker). `8f3b68b4` changes a test only. R8-1 is a weakened test pin, not a runtime hole; it is reported under code-review because of the owner rule.

### Commands and output

Lane check (warn-only; the excess is the merge of `upgrading`, 69 of the 77 files are not T389's):

```
$ python3 scripts/lane_check.py tasks/TASK_GUIDE_T389.md 5cd45e3f...HEAD
lane: C2, 77 files, 3225 lines, EXCEEDS (files 77 > 14; lines 3225 > 500); unpredicted: .claude/hooks/interrupt_trace.py, … (the files of T413, T414 and T378, and `test_merge_gate_guard.py`, `test_merge_gate_t210.py`, `tests/test_t356_middle_track.py`)
```

The named tests:

```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t389_merged_ref.py .claude/hooks/tests/test_merge_gate_guard.py .claude/hooks/tests/test_merge_gate_t210.py .claude/hooks/tests/test_t205_verify_row_branch.py tests/test_t356_middle_track.py tests/test_t413_cc_upkeep.py tests/test_t414_lean_doctrine.py
........................................................................ [ 26%]
........................................................................ [ 52%]
........................................................................ [ 78%]
............................................................             [100%]
276 passed in 11.39s
```

The other gate and hook tests:

```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_merge_gate_companion_rows.py .claude/hooks/tests/test_merge_gate_evidence.py .claude/hooks/tests/test_merge_gate_my_tasks.py .claude/hooks/tests/test_merge_gate_push_scope.py .claude/hooks/tests/test_merge_gate_t095.py .claude/hooks/tests/test_merge_gate_t211.py .claude/hooks/tests/test_t320_gh_merge_gate.py .claude/hooks/tests/test_t341_reviewer_done.py .claude/hooks/tests/test_t341_reviewer_gate.py .claude/hooks/tests/test_t380_parked_ticket.py .claude/hooks/tests/test_t400_gate_score_any_column.py .claude/hooks/tests/test_t410_own_worktree_evidence.py .claude/hooks/tests/test_locked_oracle.py .claude/hooks/tests/test_t378_guard_gaps.py
937 passed, 140 subtests passed in 66.03s (0:01:06)
```

T389's change is the same on both sides of the merge, and each commit names an allowed ticket (scratch script, read-only: `git diff`, `git log`, `git ls-tree`):

```
== T389's own change survives the merge unchanged (diff body mb..T389 == upgrading..HEAD)
  SAME docs/claude-md/tracks.md
  SAME .claude/hooks/tests/test_merge_gate_t210.py
  SAME .claude/hooks/tests/test_t389_merged_ref.py
  SAME .claude/hooks/pre_bash_block_unsafe_merge.py
== per changed hook/settings file since 5cd45e3f
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/interrupt_trace.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/post_agent_move_to_review.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/post_write_register_task.py
    9 commits,   7 name no T413-T415,   0 name neither: .claude/hooks/pre_bash_block_unsafe_merge.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/pre_tool_locked_oracle.py
    4 commits,   2 name no T413-T415,   0 name neither: .claude/hooks/tests/merge_gate_guard.py
    4 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/tests/test_agent_guide_dedup.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/tests/test_canon_symlinks.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/tests/test_complexity_matrix_pointers.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/tests/test_locked_oracle.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/tests/test_memory_channel_and_budget.py
    4 commits,   2 name no T413-T415,   0 name neither: .claude/hooks/tests/test_merge_gate_guard.py
    1 commits,   1 name no T413-T415,   0 name neither: .claude/hooks/tests/test_merge_gate_t210.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/tests/test_t324_test_run_not_work.py
    8 commits,   8 name no T413-T415,   0 name neither: .claude/hooks/tests/test_t389_merged_ref.py
    2 commits,   0 name no T413-T415,   0 name neither: .claude/hooks/tests/test_vital_slice.py
    1 commits,   0 name no T413-T415,   0 name neither: .claude/settings.json
== files under .claude/hooks/tests/ at HEAD: 126
== .claude files T389's own commits touched:
   .claude/hooks/pre_bash_block_unsafe_merge.py
   .claude/hooks/tests/merge_gate_guard.py
   .claude/hooks/tests/test_merge_gate_guard.py
   .claude/hooks/tests/test_merge_gate_t210.py
   .claude/hooks/tests/test_t389_merged_ref.py
```

Mutation checks of the leave (the test module loaded from the worktree, `OWNER_ALLOWED_HOOK_PATHS` replaced in memory, both `test_ac6` functions called; no file changed):

```
M0 as committed
    test_ac6_a_path_leave_covers_only_its_paths: pass
    test_ac6_no_hook_or_settings_change: pass
M1 leave widened to every hook path                     {"T389": (".claude/",)}
    test_ac6_a_path_leave_covers_only_its_paths: FAIL .claude/hooks/stop_review_reminder.py
    test_ac6_no_hook_or_settings_change: pass
M1b leave widened to all of .claude/hooks/
    test_ac6_a_path_leave_covers_only_its_paths: FAIL .claude/hooks/stop_review_reminder.py
    test_ac6_no_hook_or_settings_change: pass
M2 no leave at all (c5b6e327's rule)
    test_ac6_a_path_leave_covers_only_its_paths: FAIL
    test_ac6_no_hook_or_settings_change: FAIL hook or settings files changed: ['.claude/hooks/pre_bash_block_unsafe_merge.py', '.claude/hooks/tests/merge_gate_guard.py', '.claude/hooks/tests/test_merge_gate_guard.py', '.claude/hooks/tests/test_merge_gate_t210.py', '.claude/hooks/tests/test_t389_merged_ref.py']
M3 gate file only (the owner's words)
    test_ac6_a_path_leave_covers_only_its_paths: FAIL
    test_ac6_no_hook_or_settings_change: FAIL hook or settings files changed: ['.claude/hooks/tests/merge_gate_guard.py', '.claude/hooks/tests/test_merge_gate_guard.py', '.claude/hooks/tests/test_merge_gate_t210.py', '.claude/hooks/tests/test_t389_merged_ref.py']
M4 gate file + the 4 test files T389 changed
    test_ac6_a_path_leave_covers_only_its_paths: pass
    test_ac6_no_hook_or_settings_change: pass
files under .claude/hooks/tests/ that T389 never changed, yet the leave admits a T389-named commit to:
    .claude/hooks/tests/test_locked_oracle.py -> ['T413', 'T414', 'T415', 'T389']
    .claude/hooks/tests/test_t378_guard_gaps.py -> ['T413', 'T414', 'T415', 'T389']
    .claude/hooks/tests/test_merge_gate_push_scope.py -> ['T413', 'T414', 'T415', 'T389']
    .claude/hooks/tests/conftest.py -> ['T413', 'T414', 'T415', 'T389']
```

(The M2 line is cut at 230 characters by the script; the fifth name is completed here from the file table above.)

### To reach PASS

Fix R8-1 in `tests/test_t356_middle_track.py` (name the 4 files; add one negative case for another file of the folder), run `tests/test_t356_middle_track.py` again, then re-review that one commit. Nothing in the hook, the merge or the other tests needs a change.

## Review round 9

Reviewer: T389, fresh context, on commit 98a8296e2d57538a4648e0edb5dad9676ba9f413

**Verdict: PASS.** R8-1 is fixed. The T389 path leave in `test_ac6` now holds 5 exact paths (the gate file and the 4 test files T389 changed) and the matcher is exact (`rel in paths`). For every other file and every other ticket `test_ac6` gives the same answer as on `c5b6e327`. The leave's own test fails when the folder prefix comes back. No P0, P1 or P2 finding; one P3.

Scope: `git diff 0bef46ad 98a8296e` (one file, `tests/test_t356_middle_track.py`, 11 insertions, 5 deletions) and `git diff c5b6e327 98a8296e -- tests/test_t356_middle_track.py`. Startup reads: `PROJECT_SPEC.md`, `tasks/TASK_GUIDE_T389.md`, `agents/reviewer.md`, the round 8 section of this file. No code or test was edited; the mutation checks ran in memory from a scratch script. `code-review` and `security-review` were both invoked.

### Findings

#### P0 — Must Fix

None.

#### P1 — Should Fix

None.

#### P2 — Recommended

None.

#### P3 — Optional

| ID | File | Line | Finding | Confidence | Action |
|---|---|---|---|---|---|
| R9-1 | `tests/test_t356_middle_track.py` | 127-135 | The leave's test pins 2 of the 122 files of `.claude/hooks/tests/` that T389 did not change (`test_locked_oracle.py`, `conftest.py`). A later edit that adds one other file by name to the T389 tuple (mutant M7, `test_t378_guard_gaps.py`) passes both `test_ac6` tests. This is not the R8-1 defect: a folder prefix or a prefix matcher fails (M1, M3), and a named file is an edit a reviewer sees in the diff of this test file. | 100 | Optional: assert the T389 tuple has exactly its 5 names. None needed before the merge. |

R8-2 and R8-3 (both P3, round 8) are unchanged and still open as notes for the close-out.

#### Needs validation

None.

### The three checks of the spawn prompt

1. **R8-1 fixed.** Holds.
   - The leave: `tests/test_t356_middle_track.py:111-117` names `.claude/hooks/pre_bash_block_unsafe_merge.py`, `.claude/hooks/tests/merge_gate_guard.py`, `.claude/hooks/tests/test_merge_gate_guard.py`, `.claude/hooks/tests/test_merge_gate_t210.py`, `.claude/hooks/tests/test_t389_merged_ref.py`. These are the 5 `.claude` files of `git diff --name-only 0c98d472 e0036e47 -- .claude` (T389's own commits), no more and no less.
   - The matcher: `:120-124`, `if rel in paths`. The prefix branch of `8f3b68b4` (`p.endswith("/") and rel.startswith(p)`) is gone, so a folder string in the tuple matches no file (M2).
   - Not weaker than `c5b6e327` for any other file or ticket: over all 163 tracked files under `.claude` at `98a8296e`, `_allowed_tasks` holds T389 for those 5 only, and returns `['T413', 'T414', 'T415']` (the rule of `c5b6e327`) for the other 158, 122 of them under `.claude/hooks/tests/`. The fail-closed part (`:141-142`) is unchanged.
   - The leave's test fails if the leave is widened: the round 8 leave with its matcher (M1) fails `test_ac6_a_path_leave_covers_only_its_paths` on `.claude/hooks/tests/test_locked_oracle.py`; a `startswith` matcher (M3) fails on `pre_bash_block_unsafe_merge.py.bak`; `test_locked_oracle.py` added by name (M6) fails. The Supervisor's mutation check is confirmed.
   - The leave is not too narrow: with one of the 4 test files dropped (M4), or no leave (M5), `test_ac6_no_hook_or_settings_change` fails on the dropped files.
   - The comment at `:106-109` is corrected and names the round and the reason.
2. **Nothing else changed since `8f3b68b4`.** Holds. `git diff --name-status 8f3b68b4 98a8296e` lists `tasks/TASK_REVIEW_T389.md` and `tests/test_t356_middle_track.py` only. `git diff --name-only c5b6e327 98a8296e` lists the same 8 files as in round 8. The worktree was clean before this section was written.
3. **Tests.** The 7 named files: 276 passed (output below). I did not run the full suite, as told.

### Security review

The `security-review` skill was invoked. As in the rounds before, it scoped itself to the main checkout's diff against the remote (other tasks' files), so I applied its method and filters to `0bef46ad..98a8296e` by hand. **No finding.** The commit changes one test file: a tuple, a one-line matcher, two more negative cases and a comment. It adds no runtime path, reads no outside input (the paths come from `git diff --name-only` in the repo, as before) and changes no hook. The change narrows what a commit that names T389 may touch unseen; it widens nothing.

### Commands and output

Lane check (warn-only; the test file was not in the guide's predicted list, as round 8 noted):

```
$ python3 scripts/lane_check.py tasks/TASK_GUIDE_T389.md 0bef46ad...HEAD
lane: C2, 1 files, 16 lines, FITS; unpredicted: tests/test_t356_middle_track.py
```

What changed:

```
$ git diff --name-status 8f3b68b4 98a8296e
M	tasks/TASK_REVIEW_T389.md
M	tests/test_t356_middle_track.py
$ git diff 0bef46ad 98a8296e --stat
 tests/test_t356_middle_track.py | 16 +++++++++++-----
 1 file changed, 11 insertions(+), 5 deletions(-)
$ git diff --name-only 0c98d472 e0036e47 -- .claude
.claude/hooks/pre_bash_block_unsafe_merge.py
.claude/hooks/tests/merge_gate_guard.py
.claude/hooks/tests/test_merge_gate_guard.py
.claude/hooks/tests/test_merge_gate_t210.py
.claude/hooks/tests/test_t389_merged_ref.py
```

The named tests:

```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_merge_gate_guard.py .claude/hooks/tests/test_t389_merged_ref.py tests/test_t356_middle_track.py tests/test_t413_cc_upkeep.py tests/test_t414_lean_doctrine.py .claude/hooks/tests/test_merge_gate_t210.py .claude/hooks/tests/test_t205_verify_row_branch.py
........................................................................ [ 26%]
........................................................................ [ 52%]
........................................................................ [ 78%]
............................................................             [100%]
276 passed in 12.14s
$ python3 -m pytest -q -p no:cacheprovider tests/test_t356_middle_track.py
8 passed in 0.09s
```

Mutation checks of the leave (the test module loaded from the worktree; `OWNER_ALLOWED_HOOK_PATHS` and, where named, `_allowed_tasks` replaced in memory; both `test_ac6` functions called; no file changed):

```
M0 as committed
    test_ac6_a_path_leave_covers_only_its_paths: pass
    test_ac6_no_hook_or_settings_change: pass
M1 8f3b68b4 leave (folder prefix) + 8f3b68b4 matcher
    test_ac6_a_path_leave_covers_only_its_paths: FAIL .claude/hooks/tests/test_locked_oracle.py
    test_ac6_no_hook_or_settings_change: pass
M2 folder prefix re-added to the tuple, committed exact matcher
    test_ac6_a_path_leave_covers_only_its_paths: pass
    test_ac6_no_hook_or_settings_change: pass
M3 committed tuple, startswith matcher
    test_ac6_a_path_leave_covers_only_its_paths: FAIL .claude/hooks/pre_bash_block_unsafe_merge.py.bak
    test_ac6_no_hook_or_settings_change: pass
M4 one test file dropped (test_merge_gate_t210.py)
    test_ac6_a_path_leave_covers_only_its_paths: pass
    test_ac6_no_hook_or_settings_change: FAIL hook or settings files changed: ['.claude/hooks/tests/test_merge_gate_t210.py']
M5 no leave
    test_ac6_a_path_leave_covers_only_its_paths: FAIL
    test_ac6_no_hook_or_settings_change: FAIL hook or settings files changed: ['.claude/hooks/pre_bash_block_unsafe_merge.py', '.claude/hooks/tests/merge_gate_guard.py', '.claude/hooks/tests/test_merge_gate_guard.py', '.claude/hooks/tests/test_merge_gate_t210.py', '.claude/hooks/tests/test_t389_merged_ref.py']
M6 extra file added: test_locked_oracle.py
    test_ac6_a_path_leave_covers_only_its_paths: FAIL .claude/hooks/tests/test_locked_oracle.py
    test_ac6_no_hook_or_settings_change: pass
M7 extra file added: test_t378_guard_gaps.py (not pinned)
    test_ac6_a_path_leave_covers_only_its_paths: pass
    test_ac6_no_hook_or_settings_change: pass
M8 leave as a bare string (substring match)
    test_ac6_a_path_leave_covers_only_its_paths: FAIL
    test_ac6_no_hook_or_settings_change: FAIL hook or settings files changed: ['.claude/hooks/tests/merge_gate_guard.py', '.claude/hooks/tests/test_merge_gate_guard.py', '.claude/hooks/tests/test_merge_gate_t210.py', '.claude/hooks/tests/test_t389_merged_ref.py']
tracked files under .claude at 98a8296e: 163; under .claude/hooks/tests/: 126
files where _allowed_tasks holds T389: 5
    .claude/hooks/pre_bash_block_unsafe_merge.py
    .claude/hooks/tests/merge_gate_guard.py
    .claude/hooks/tests/test_merge_gate_guard.py
    .claude/hooks/tests/test_merge_gate_t210.py
    .claude/hooks/tests/test_t389_merged_ref.py
other files whose allowed list differs from c5b6e327's ['T413','T414','T415']: 0
```

M2 passes because the exact matcher makes a folder string match no file: the tuple entry is inert, so nothing is widened. M7 is R9-1.
