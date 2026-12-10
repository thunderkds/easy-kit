# TASK_REVIEW — T348

> Port of local T327 (`0cd9d7ba`). The reviewer's findings come first; the Supervisor's section is last.

## Reviewer findings (fresh-context, T348)

**Verdict: PASS** — P0: 0, P1: 0, P2: 2, P3: 2. Reviewed `b56261e9`; confirmed again at tip `56232f5c`. At `b56261e9` alone the verdict would be FAIL on AC 9 (5 new suite failures vs `main`); the Supervisor's later commits `8d2eb8de` and `56232f5c` clear 4 of them (see Evidence).

**Port fidelity.** The gate and Stop-check diff equals `git diff 0cd9d7ba^1 0cd9d7ba` except two lines: `_session_holds(transcript_path, since, task_id)` counts over the T372 onset window (`since` is never later than `when`, so the count can only grow: fail closed), and the cap message sits after `since`/`started`. T354 `_closed_out_since(...)` in `bound` and T372 `_stamped_start_since` are kept. The ported tests differ from T327's only by the rename and the heading-line lookup (P1/P2/P3 port decisions hold). Doctrine, AGENTS.md sentence, site paragraph (T321 and T317 wording kept) and the template match T327.

**Security review (by hand).** Fails closed: `LOOP_BOUND` is reset at the top of `main()` and set only by a successful `[admin]` loop binding; the narrowing drops only tasks in `loop_others` (this session's own), every other board task keeps every check; the `main` push judges against `_remote_main`, and `None` makes `branch_carries_task_work` return True (block); the cap check runs before the binding; a task this session touched that `worked_on` misses is not in `loop_others`, so it still blocks. No new input, path, env or shell surface. Tag-in-prompt (AC 8) pinned by the ported tests.

**Findings.**
- P2 `.claude/hooks/tests/test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` is red on this branch (merge-base with `main` holds the old gate). Same shape on every earlier gate task branch (T372, T346 merged after T324); it should pass after the merge. AC 9 is not literally met; the Supervisor should record it as expected. Not run after a merge.
- P2 `merge_gate_guard.AUTHORISED_TASKS` gets T348 (`8d2eb8de`), authorised by the Supervisor citing the board row and "yes, register T347–T349". Other entries cite a user gate sign-off. The user should confirm this one.
- P3 comment typo `# T348/T348:` in `admin_refusal` (`pre_bash_block_unsafe_merge.py`, near line 2819): one should be T327.
- P3 the Stop-check `Paused: unsure` skip is not scoped to `[admin]` (the guide lists this as out of scope).

### Round 1 checks

| Check | Command / result |
|-------|------------------|
| Verification Command | `CLAUDE_TRACE_ANCHOR_DIR=<tmp> python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t348_admin_parallel.py .claude/hooks/tests/test_t348_loop_main_push.py .claude/hooks/tests/test_t317_loop_binding.py .claude/hooks/tests/test_t310_admin_unsure_stop.py .claude/hooks/tests/test_agent_guide_dedup.py tests/test_t322_session_tags_docs.py` at `b56261e9`: `111 passed in 5.64s` |
| Full suite, `main` (`c5a500c5`) | `python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests`: `101 failed, 8290 passed, 7 skipped` (environment failures: memory budget, tilde, agent_ws, token meter and others) |
| Full suite, `b56261e9` (clean detached worktree) | `106 failed, 8313 passed, 7 skipped`; 5 new vs `main`: `test_stop_auto_mode_check.py::test_merge_gate_is_untouched`, `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main`, `tests/test_auto_mode.py::test_ac4_merge_gate_file_is_unchanged`, `tests/test_claude_md_slim.py::test_agents_md_is_at_most_22470_bytes` (AGENTS.md 22489 bytes), `tests/test_t341_gate1_doctrine.py::test_ac7_every_gate_commit_since_the_base_names_an_authorised_task` |
| At tip `56232f5c` | the same 6 test files plus the Verification Command files: `1 failed, 81 passed`; the one failure is the t324 pin above |
| new test(s) cover acceptance criteria | `test_t348_admin_parallel.py` + `test_t348_loop_main_push.py` (111 passed above) |
| auto verify / verify | not run by the reviewer |

## Round 2

**Verdict: PASS** — P0: 0, P1: 0, P2: 1, P3: 1. Reviewed tip `c47504f2` (commits `8d2eb8de`, `56232f5c`, `c47504f2` since round 1's `b56261e9`).

**Round 1 findings.**
- AC 9 failures (4 of 5): closed. `AGENTS.md` is 22470 bytes (`test_agents_md_is_at_most_22470_bytes` passes); `T070_BASELINE_REF` points to `8d2eb8de`, the AGENTS.md commit, and `git diff 8d2eb8de c47504f2 -- AGENTS.md` is empty. T348 is on `AUTHORISED_TASKS`, so `test_t341_gate1_doctrine.py` AC 7 and the two gate-untouched pins pass.
- P2 `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main`: still red (merge-base holds the old gate); same shape as every earlier gate task branch. Open, expected: it should pass after the merge. AC 9 is met except this one pin.
- P2 allowlist sign-off: closed as worded. The entry now reads "Supervisor sign-off under session `[admin]`", the same form as T323/T326/T341 and the `merge_gate_guard.py:22-23` rule. The user may still note that it is the Supervisor's own sign-off.
- P3 comment typo `# T348/T348:`: fixed (`c47504f2`, comment only; the gate diff `8d2eb8de..c47504f2` is that one line).
- P3 `Paused: unsure` skip not scoped to `[admin]`: open, out of scope per the guide.

**New commits.** The AGENTS.md sentence drops "whole" and "then" ("hold for the session until `[stop]` or another tag: the Supervisor works the board, up to 3 at once with `[admin]`"); meaning unchanged, "up to 3" and `### Session tags` kept, doctrine tests pass. No code behaviour changed since round 1: the only gate edit is a comment. Security review: no new input, path, env or shell surface; the fail-closed findings of round 1 stand. The allowlist edit is a test-side audit trail, not a gate bypass.

### Round 2 Evidence

| Check | Command / result |
|-------|------------------|
| Verification Command | `CLAUDE_TRACE_ANCHOR_DIR=<tmp> python3 -m pytest -q -p no:cacheprovider` on the guide's 6 files at `c47504f2`: `111 passed in 3.84s` |
| Extra files | `CLAUDE_TRACE_ANCHOR_DIR=<tmp> python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_stop_auto_mode_check.py tests/test_auto_mode.py tests/test_t341_gate1_doctrine.py tests/test_claude_md_slim.py`: `229 passed in 11.11s` |
| t324 pin | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t324_test_run_not_work.py`: `1 failed, 148 passed` (`test_ac3_the_merge_gate_is_byte_identical_to_main`, expected before the merge) |
| Full suite | not re-run in round 2; the 4 round 1 new failures are covered by the files above |

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t348_admin_parallel.py` (AC 1-8), `.claude/hooks/tests/test_t348_loop_main_push.py` (AC 4, `main` push); repointed pins `test_t317_loop_binding.py` (AC 3), `tests/test_t322_session_tags_docs.py`, `test_agent_guide_dedup.py` (`8d2eb8de`). Verification Command at `c47504f2`: `111 passed` (round 2) |
| Full smoke suite still green (no regression) | ☑ pass | `main` @ `c5a500c5`: `101 failed, 8290 passed, 7 skipped, 384 subtests passed in 508.01s`. Branch @ `b56261e9`: `106 failed, 8313 passed`; the 5 new failures were fixed in `8d2eb8de`/`56232f5c` except `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main`, which compares the gate with the branch's fork point and passes once merged (decision 7) |
| verify | ☑ pass | auto-run by hook, session 49adee05-73e4-4e41-a1a9-bfdcd6c11dfe, commit 00c265c80091ef1cb147a5641a8c2f7f772db3bd, log .claude/verify-runs/T348-00c265c80091.log — pass; done not moved: Gate 5: the tests row is not `☑ pass` with pasted output; Gate 6: the `UI: Visual regression` row is blank; Gate 6: the `UI: Design-system compliance` row is blank; Gate 6: the `UI: Responsiveness` row is blank |
| **Companion score (easy-verifier)** | ☑ N/A | easy-verifier was not run for this task (optional tool) |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI component: `site/docs.html` gets doc sentences only, pinned by `tests/test_t322_session_tags_docs.py` |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | text only, no markup, style or token change |
| **UI: Responsiveness at target viewports** | ☑ N/A | text only, no layout change |

## Demonstration

- **BEFORE** (Supervisor, 2026-11-26T08:46:29Z, before commit `dba778c5` existed; the two new test files copied into a clean detached worktree of `main` @ `c5a500c5`): `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t348_admin_parallel.py .claude/hooks/tests/test_t348_loop_main_push.py`: `18 failed, 10 passed in 3.34s`. Failing examples: `test_ac1_admin_loop_pushes_the_task_branch_while_the_session_holds_another_task`, `test_ac2_a_4th_held_task_refuses_the_loop_binding_and_names_the_cap[in-progress]`, `test_ac5_a_paused_unsure_ticket_is_reported_not_checked_and_not_rewritten`, `test_main_push_after_the_loop_merge_is_not_blocked_by_another_held_task`. 10 tests pass on `main` as well (not listed one by one).
- **AFTER** (branch `c47504f2`): the same two files pass, inside the Verification Command's `111 passed`.
- **DELTA**: under `[admin]` the merge gate binds a loop task while the session holds up to 3 tasks, refuses a 4th naming the cap, and the Stop check skips a `Paused: unsure` ticket while its row is In Progress.
- **WITNESS**: the fresh-context reviewer, rounds 1 and 2 (PASS), which did not write the code.

## Auto decisions

Mode: auto
1. T351 and T349 were skipped by the session loop for T348 — RULE: `docs/claude-md/tracks.md:964` "A ticket is ready when it is in Todo, every `Depends on` task is Done, and it is not claimed by another live session"; T351 needs a release repo and a CI push secret the Supervisor does not have (`docs/claude-md/tracks.md § Stops that stay` "a login or secret the Supervisor does not have"), T349's row says "still needs the user's choices on the artifact". T378 (P0) is In Progress, claimed by session `d29c414e` (`.claude/hooks/.state/active_task.d/d29c414e-…`, last commit `4d648091` 2026-11-26 14:59 +0700).
2. The design (cap 3, serial merges, a stop pauses only its ticket, the session report) is ported unchanged, not reopened — FACT: `tasks/TASK_GUIDE_T348.md:32 "**Design decisions**"`: the user settled them on 2026-11-16, and the port does not reopen them.
3. The cap counts held tasks over the T372 onset window (`since`), not the latest tag request (`when`) — DEBATED: option A, all three agree. Advocate 1: A, `since` is never later than `when` so the count can only go up (fail closed), `.claude/hooks/pre_bash_block_unsafe_merge.py:2823 "since = onset[1] if onset is not None and onset[0] == tag and onset[1] <= when else when"`; Advocate 2: A, main already passed `since` to `_session_holds`, the same window as the start checks, `docs/claude-md/tracks.md:987 "Its row stays In Progress, so it still counts toward the 3."`; Advocate 3: A, the smaller change: with `when`, a repeated "continue the next tasks [admin]" would refuse an earlier loop task's merge again (the T372 regression) and drop held tasks from the count, `docs/claude-md/tracks.md:1029 "A later request with the same tag (for example a reply that only mentions `[admin]`) does not move it"`
4. `### Session tags` stays below `### Admin tag` (T327 had moved it); the doctrine test helper finds the heading line — RULE: `AGENTS.md § Karpathy Engineering Principles` "Surgical Changes … Touch only code required by the task".
5. Ported tests and labels renamed T327 → T348 on added lines only — FACT: `PROJECT_KANBAN.md:98 "renumbered 2026-11-24 — upstream T327 is a different task"`; main's `(T327)` cleanup references stay.
6. `test_agent_guide_dedup.py` `T070_BASELINE_REF` repointed `7863a113` → `53319367`, not deleted — RULE: `.claude/hooks/tests/test_agent_guide_dedup.py:152 "Repointed, NOT deleted."`
7. `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` stays red on the branch and is not changed — FACT: `.claude/hooks/tests/test_t324_test_run_not_work.py:154 "merge-base", "HEAD", "main"` (the fork point): any branch that changes the gate fails it until the merge; on `main` after the merge the fork point is `HEAD` and the file is equal.
8. T348 added to `AUTHORISED_TASKS` as a Supervisor sign-off under session `[admin]` — RULE: `.claude/hooks/tests/merge_gate_guard.py:22 "**Adding a task is the record.** A task that must touch the gate adds its ID to `AUTHORISED_TASKS`"`, line 23 "with the Supervisor's sign-off"; same form as T323, T326, T341.
9. The reviewer's first `Evidence` heading is renamed `Round 1 checks`; no result or note under it changed. The auto close-out and the merge check read the first heading that starts with `Evidence`, so they read that table and not `## Evidence` — FACT: `.claude/hooks/lib/guide_sections.py` `slice_section` "Return the body under `## <heading>` / `### <heading>`, or None."
10. The branch takes in `main` and the auto verify runs again on that commit. The earlier pass at `00c265c8` closed nothing (its `Paused: done not moved` line below), and its retry note in `Not done:` is replaced by the unwritten slot — RULE: `docs/claude-md/tracks.md § Auto verify (Stop hook)`: only that run writes the `verify` result.
Checks: tests — Verification Command `111 passed` at `c47504f2`; full suite `main` 101 failed vs branch 106 failed at `b56261e9`, 4 of the 5 new fixed, 1 expected (decision 7); reviews — round 1 PASS (P0 0/P1 0/P2 2/P3 2), round 2 PASS (P0 0/P1 0/P2 1/P3 1), code-review and security-review applied by hand (auto-checked, not /verify)
Memory: nothing new yet (the memory pass runs after the merge, on `main`)
Not done: merge (admin: after the auto verify pass); auto verify: running (T182)
Paused: done not moved — the verify result is not confirmed by its run record (the merge gate's rule); Gate 5: the tests row is not `☑ pass` with pasted output; Gate 6: the `UI: Visual regression` row is blank; Gate 6: the `UI: Design-system compliance` row is blank; Gate 6: the `UI: Responsiveness` row is blank; report incomplete: auto verify slot
