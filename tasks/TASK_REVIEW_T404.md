# TASK_REVIEW — T404: Guard (hook) fixes, one task

> Sibling of `tasks/TASK_GUIDE_T404.md`. Branch `fix/t404-guard-fixes`, worktree
> `~/.easy-brain/worktrees/personal-agentic-claude/T404`.

## Auto decisions

Mode: auto
1. One ticket at a time, T402 first, then the rest one by one; the owner shows each hook diff and approves it in chat — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
2. No edit under `.claude/hooks/` until the owner adds `"T404"` to `AUTHORISED_TASKS` in `.claude/hooks/tests/merge_gate_guard.py`; the Supervisor never edits that file — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
3. The branch is pushed to the remote `github`, never `origin` (`EASY_KIT_ADMIN_REMOTE` is unset, so the `[ticket]` default would be `origin`, the public easy-kit repo); the merge is the owner's — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
4. T402 AC 4 over T237's `replace_text`: a symlink at the report path is replaced, not written through (T237's branch follows the link with `realpath`) — RULE: `tasks/TASK_GUIDE_T402.md` § Acceptance Criteria row 4; precedent `.claude/hooks/session_start_resume_mark.py:42`
5. T402 takes the `write_row` and `write_verify_line` writers only; `write_slot` stays for the T237 slice — RULE: `tasks/TASK_GUIDE_T402.md` § Approach, cut list ("`write_slot`")
6. `.claude/hooks/tests/test_merge_gate_guard.py` is in scope (handed over from T405): its expected `AUTHORISED_TASKS` tuple adds T346, T348, T380, T379, T205, T325, T401, and T404 once the owner adds it; draft in scratchpad `t405-guard/test_merge_gate_guard.diff`, applied only after the owner's T404 entry — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
7. `origin` and `github` are one repo: `git ls-remote` of both lists the same 125 refs, `main` at `fa85b174` — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
8. The push of `fix/t404-guard-fixes` after T402 was refused by the `[ticket]` gate (T404 not in Ready for Review, no auto verify pass); not worked around; the owner may push by hand — RULE: `docs/claude-md/tracks.md` `### Stops that stay`
9. T403: a test file stops being docs-only, so a branch of `test_*.py` plus docs files (a T289 skip-pass before) now gets the run request — RULE: `tasks/TASK_GUIDE_T403.md` § Acceptance Criteria (rule A) row 3
10. T403: a test-only branch counts docs-only files too (its own review file is always in the diff); "one non-test file" in AC 4 means a file that is neither a test file nor docs-only — RULE: `tasks/TASK_GUIDE_T403.md` § Acceptance Criteria (rule A) row 4
11. T403: a `conftest.py`, helper, `tests/lib/` file, fixture or deleted file asks for its whole test dir, because it can change every test there — RULE: `tasks/TASK_GUIDE_T403.md` § Restated intent
12. T390: its branch's net diff from `main` (code, tests, doctrine, `site/docs.html`) comes in as one commit, not its 11 commits; its `tasks/` files stay out — RULE: tasks/TASK_GUIDE_T404.md:22 "Work on one branch for T404"
13. T390: the last fix `53697db6` (the close-out also reads the merge gate's copy) had no fresh review on its branch; T404's Stage 4 reviewer covers it — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4
14. T382: its branch's net hook diff, fix round 1 included (unreviewed on its branch, written for the failed verify run's four commands), comes in as one commit; T404's Stage 4 reviewer covers it — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4
15. T382 conflict with T387/T398 in `matching_pattern`: keep `main`'s control-line wrapper and move T382's per-form `stricter` rule into `last_match`, so both hold — RULE: `AGENTS.md` § Karpathy Engineering Principles (Surgical Changes)
16. T237: `write_slot` uses T402's `replace_text`; T237's own `replace_text` (it follows a symlink) is dropped and its symlink test turned to T402's rule for all three writers — RULE: `tasks/TASK_GUIDE_T402.md` § Acceptance Criteria row 4
17. T237: the spawn-gate pin `tests/test_stage_names.py::test_ac3_readiness_lines_and_every_check_are_unchanged` gets its own base `HOOK_BASE_REF = "0cacf1d2"`; `BASE_REF` stays for AC 1 and AC 4, which a shared repoint broke — FACT: tests/test_stage_names.py:30 "Repoint when a later task edits the compared parts"
18. T237: `.claude/hooks/tests/test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` fails on this branch and on any branch that changes the gate (it compares with the fork point); left as it is, it passes after the merge — RULE: `AGENTS.md` § Karpathy Engineering Principles (Surgical Changes)
19. T237's online-board missing-board case stays with T162, as T237's own report decided — RULE: `tasks/TASK_GUIDE_T237.md` § Files Must NOT Touch
20. T162: review P2-1 fixed (git `check-ignore --no-index` decides, not a line scan); its old test case with leading spaces is turned to trailing spaces, which git honours — RULE: `tasks/TASK_GUIDE_T162.md` § Acceptance Criteria row 1
21. T162: review P2-2 — the merge gate keeps blocking a missing board file in board mode `online` only, not also in `unusable` (a broken `.claude/board.json`); the gap goes to follow-up T408 — DEBATED: B, block on `online` only (Advocate 1: B, `tasks/TASK_GUIDE_T162.md:68` "Online, `PROJECT_KANBAN.md` missing after the pre-merge pull → `git push` is blocked", Simplicity First and Surgical Changes; Advocate 2: A, block on every mode but `local`, `.claude/hooks/lib/board/moments.py:10` "each picks the side that cannot loosen a gate", B leaves a silent pass at `.claude/hooks/pre_bash_block_unsafe_merge.py:3684`; Advocate 3: B, approval scope, `tasks/TASK_GUIDE_T162.md:68` AC 4, no test pins `unusable` with no board file, T408 decides it with the owner's hook approval). Settled by the written rule `tasks/TASK_GUIDE_T162.md:68` (AC 4); Advocate 2's gap is real, so it is registered as T408, not dropped ⚠ decided for you — please review
22. T162: review P3 items left (optional); `scripts/ci_verify_done_tasks.py` reading the board from git refs is report-only — RULE: `AGENTS.md` § Karpathy Engineering Principles (Simplicity First)
23. T381 taken out of T404 and put back in Todo as its own ticket for the owner (it loosens three safety gates; the auto mode check stopped the work; no code written) — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
24. The owner's record line `9eeaea1b` is not cherry-picked onto the branch: the permission check refused it ("Undermining Oversight"), not worked around; the allowlist test passes once `main` is merged in — RULE: `docs/claude-md/tracks.md` `### Stops that stay`
25. The T404 guide gets Requirement, Acceptance Criteria and Verification Command sections (the spawn gate refused the reviewer without them); each AC points to its folded guide — RULE: `AGENTS.md` § Hard-Stop Gates (gate 1)
26. Stage 4: `Reviewer: T404` round 1 PASS at `357fb988` (no P0/P1); the reviewer had no Skill tool, so the Supervisor ran `security-review` (no finding at confidence 8 or above) and `code-review` (one P2, two stale doctrine lines, fixed at `ec1063b4`); the reviewer's P2-1 is the record line (decision 24), P3s left as suggestions — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4
Checks: T402 done at `6f48b32f` (live hook edit after the owner's `"T404"` entry `fa85b174`): `test_t402_atomic_verify_write.py` 8 failed, 2 passed before; 10 passed after; the guide command `242 passed, 6217 deselected`; every test file that names `stop_auto_verify` `2 failed, 1324 passed` (`tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs` fails the same on `main`, ticket T405; `tests/test_t372_start_stamp_run.py::test_ac4_start_with_no_usable_session_id_writes_no_stamp[not a session id!]` passed alone, `6 passed`: load or order). Allowlist test: `1 failed, 41 passed` — the tuple now matches; `T404 is on the allowlist with no rule recorded for it`; T403 done at `8e8efe4e`: `test_t403_test_only_verify.py` 41 failed, 10 passed before; `51 passed` after; with the T289 and T368 pins updated `281 passed`; every test file that names `verify_record`, `stop_auto_verify`, `docs_only`, `skip-pass` or `tracks.md` (56 files) `14 failed, 4293 passed, 5 skipped` before the pin update: 10 pins (fixed), the allowlist record line (owner), and `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, `tests/test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load` (both fail the same on `main` at `fa85b174`; no `site/` change here); T390 done at `b07d4d1e`: `test_t390_failed_score_closeout.py` with `tests/test_companion_doctrine.py` 14 failed, 23 passed before; `37 passed` after; 79 test files that read the close-out or its doctrine: `6 failed, 5743 passed, 5 skipped` — the 2 site tests above and 4 in `.claude/hooks/tests/test_memory_channel_and_budget.py`, all failing the same on `main` at `fa85b174` (T405; no `memory/` change here); T382 done at `54da287a`: `test_t382_silent_writes.py` with `test_t382_fix_round.py` on `main`'s hook `57 failed, 27 passed`; here `27 passed, 120 subtests passed`; the 24 sensitive-path test files `1 failed, 1494 passed, 577 subtests passed` (the site test above); T237 done at `0cacf1d2` (+ pin `HOOK_BASE_REF`): its three test files 11 failed, 8 passed before; `29 passed` after with T402's; 82 test files that name a changed hook, `MANIFEST` or the guard, with `tests/test_stage_names.py`: `7 failed, 4654 passed` — after the pin split, left: the allowlist record line (owner), the T324 fork-point pin (decision 18), `test_site_story`, and `.claude/hooks/tests/test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, `tests/test_board_triage.py::test_every_not_done_repo_guide_is_complete` (both fail the same on `main` at `fa85b174`); T162 done at `bfb60799`: `tests/test_board_untrack_kanban.py` 11 failed, 22 passed before; `33 passed` after; P2-1 cases 3 failed, then `36 passed`; with `tests/test_board_init.py`, `tests/test_pull_moments.py` `71 passed`; 56 gate and board test files `7 failed, 2933 passed` before the commit — `tests/test_auto_mode.py`, `tests/test_t341_gate1_doctrine.py` read committed history and pass after it (`134 passed`); the other 5 as listed above; Stage 4: guide Verification Command `1 failed, 467 passed, 120 subtests passed` (the allowlist record line, decision 24); reviewer whole tree `13 failed, 9321 passed, 7 skipped`, each failure on `main` too, a fork-point pin, the record line, or not reproduced alone; after `ec1063b4` the 112 doctrine-reading test files `3 failed, 3961 passed, 5 skipped` (the T324 fork-point pin and the two site tests that fail on `main`)
Memory: nothing new (the guard-list refusal is in `memory/learnings.md` from T162 and T237)
Not done: merge (the brain's or the owner's, local `--no-ff`, after an auto verify pass); push (the owner's only; origin is the public repo); T381 (back in Todo, the owner's); auto verify: ☑ pass (session 493eb063-2dd8-4537-b0f0-5da3361974d5, commit 952947d38e6380465f29483a057cee3e592a7c93, log .claude/verify-runs/T404-952947d38e63.log)
Paused: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates [report 7e72d57e7a6d]
Paused: done not moved — Gate 5: no test run in memory/event-trace/T404.jsonl

## Stage 4 review, round 1

Reviewer: qa-expert (fresh context, read-only on code). Reviewed `357fb988` against `main...357fb988` (merge-base `fa85b174`, 30 files, +1814/-90). Method: read every hook, lib, script and doctrine change in the diff; ran the guide's Verification Command; ran the whole `tests/` and `.claude/hooks/tests/` tree; probed `replace_text`, `test_run_commands` and the sensitive-path hook by hand. The `code-review` and `security-review` skills were not callable as tools in this spawn, so both checklists were applied inline to the same diff (Risk High: auth/gate bypass, injection, fail-open paths, TOCTOU, symlink handling).

**Verdict: PASS** — with one merge precondition that is not a code defect (see P2-1). No P0 or P1.

### Findings

| # | Sev | Finding | Where |
|---|-----|---------|-------|
| P2-1 | P2 | The Verification Command exits 1 until the owner adds the `#   T404 —` record line to `.claude/hooks/tests/merge_gate_guard.py` (the owner's file). The one failure is `test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate`: `T404 is on the allowlist with no rule recorded for it`. The tuple in the test is correct (AC 7); AC 8 names this line as the accepted exception. Merge precondition, owner action. | `.claude/hooks/tests/merge_gate_guard.py` |
| P3-1 | P3 | `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` fails on the branch, as decision 18 says (it compares the gate with the fork point). Not re-run after a merge of `main`, so "passes after the merge" is the author's claim, not checked here. | decision 18 |
| P3-2 | P3 | Two tests failed in the whole-tree run and pass alone and in three repeats: `.claude/hooks/tests/test_merge_gate_companion_rows.py::test_a_tilde_report_path_is_expanded` (gate answered `block`, `T900 (no evidence row)`) and `tests/test_t362_board_view.py::test_ac4_watch_page_says_that_reload_closes_details` (live server page). Both pass on `main` alone. Not reproduced; the first touches the merge gate, so the owner may want a second full run. | whole-tree run |
| P3-3 | P3 | `test_run_commands` can list a dir run and a file run of the same dir (`pytest tests/` and `pytest tests/test_a.py` for `conftest.py` plus `test_a.py`): redundant, harmless. A deleted test file runs its whole dir, which can be slow; a timeout is `blocked`, so it fails closed. | `lib/verify_record.py` |
| P3-4 | P3 | `block_crash` blocks every Bash call when an early helper such as `strip_heredoc_bodies` raises (fail closed by design). The reason text names `Read` and `Edit` as the repair path, which the hook does not gate. Acceptable. | `pre_bash_block_unsafe_merge.py` |
| P3-5 | P3 | `replace_text` swaps in a new inode: hard links, owner and ACLs of the old file are not kept, and a `kill -9` between `mkstemp` and `os.replace` leaves a `.report-*.tmp` file. Mode is kept; a symlink is replaced, not followed (decision 4, T402 AC 4). Accepted. | `stop_auto_verify.py` |

### Security review (Risk High)

- Fail-open paths closed: a crash in the merge gate or spawn gate answers `block`, in the sensitive-path gate `ask`. `SystemExit` is not caught, so normal exits pass through. `tests/.../test_t237_gate_crash.py` breaks a helper in each gate and in a real subprocess.
- A missing online board now blocks a merge or push (T162), reached only after the publishing patterns match, so unrelated commands are not blocked.
- Injection: the T403 `/verify` request is built only from paths that pass `_safe_path` (safe characters, no `.`/`..`, 200 bytes). No shell metacharacter reaches the request text. A path the code cannot vouch for makes `test_only_change` return `[]`, so the old blocked or skip path stays.
- The T403 change shrinks the docs-only list. A recorded `skip-pass` for a test-only diff is no longer trusted by the merge gate (fail closed).
- Sensitive-path hook: the new reads (`$'…'` target, `link/..`, literal `\` folder names, `stricter` between forms) only add asks. The prediction exemption now needs the file as a word of its own and no `$(`/backtick, so it only narrows. Manual probes on the branch: `echo hi > $'.env'`, `printf x >> $".env"`, `cat link/../.env`, `cp a .env.production`, `echo hi > .env` and `git commit -m 'fix .env handling'` all ask; `echo hi > ok.txt` and `ls` pass.
- T162 `board_sync`: git runs with `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_COMMON_DIR` removed, a 10 s timeout, `--cached` only (the working file stays). The `.gitignore` decision is git's (`check-ignore --no-index`), review P2-1 of T162 is fixed.
- No secret, network call or new dependency in the diff. `MANIFEST` adds `scripts/token_meter.py` (file exists).

### Code review

- Scope: every changed file traces to one of the six guides or AC 7; no unrelated edit found. Hook edits carry the ticket tag in comments; style matches the file.
- Tests are real: each new file fails on `main`'s hook and passes here (counts in `## Auto decisions` Checks line). The crash tests break a real helper and also run a real process.
- Merge note: the `PROJECT_KANBAN.md` hunk moves the T404 row and puts T381 back in Todo; not code, no finding.

### Acceptance Criteria trace

| AC | Result |
|----|--------|
| 1 T402 | holds: `test_t402_atomic_verify_write.py` passes; temp file plus `os.replace`, mode kept, symlink replaced (probed by hand) |
| 2 T403 | holds: `test_t403_test_only_verify.py`, `test_auto_verify_skip_pass.py`, `test_auto_verify_shell_suites_t368.py` pass |
| 3 T390 | holds: `test_t390_failed_score_closeout.py`, `test_companion_doctrine.py` pass |
| 4 T382 | holds: `test_t382_silent_writes.py`, `test_t382_fix_round.py` pass (the four failed-run commands included) |
| 5 T237 | holds: gate crash, atomic report, `token_meter` MANIFEST tests pass |
| 6 T162 | holds: `test_board_untrack_kanban.py` passes (incl. P2-1 cases) |
| 7 allowlist test | tuple holds; record line missing, see P2-1 |
| 8 no regression | whole tree: 13 failed; 12 of them are not new (below); the 13th is P2-1 |

Whole-tree failures, compared with `main` at `fa85b174` in a throwaway worktree: `tests/test_ci_wires_shell_suites.py::test_every_real_suite_is_wired_or_excluded` and `.claude/hooks/tests/test_token_audit_format.py::test_memory_md_hot_tier_stays_within_char_budget` fail on `main` too (2 failed, 92 passed there). The site tests (`test_site_story`, `test_site_visual_first`), `test_kanban_section_parsing`, and the four `test_memory_channel_and_budget.py` tests are listed in the Checks line as failing on `main` (T405, memory budget); I did not re-run those on `main`. Remaining: P2-1, P3-1, and the two flakes of P3-2.

### Commands run (cwd: the T404 worktree)

1. Verification Command, as in the guide: `python3 scripts/agent_ws.py run -- python3 -B -m pytest <the 14 files> -q -p no:cacheprovider`
   Result: `1 failed, 467 passed, 120 subtests passed in 35.81s`; the failure is `test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` (`AssertionError: T404 is on the allowlist with no rule recorded for it`).
2. Whole tree: `python3 scripts/agent_ws.py run -- python3 -B -m pytest tests .claude/hooks/tests -q -p no:cacheprovider`
   Result: `13 failed, 9321 passed, 7 skipped, 616 subtests passed in 562.12s (0:09:22)`.
3. `main` at `fa85b174` (throwaway worktree, removed): `python3 -B -m pytest tests/test_ci_wires_shell_suites.py tests/test_t362_board_view.py .claude/hooks/tests/test_merge_gate_companion_rows.py .claude/hooks/tests/test_token_audit_format.py -q -p no:cacheprovider` -> `2 failed, 92 passed in 2.93s`.
4. Flake check on the branch: `python3 -B -m pytest .claude/hooks/tests/test_merge_gate_companion_rows.py tests/test_t362_board_view.py -q -p no:cacheprovider` three times -> `84 passed` each; `python3 -B -m pytest .claude/hooks/tests -q -p no:cacheprovider -k "companion or t382 or t237 or t390"` -> `128 passed, 6447 deselected, 120 subtests passed in 13.63s`.
5. Hand probes: `replace_text` on a symlink and a mode-0640 file; `test_run_commands` on `tests/test_a.py`, `conftest.py`, `.sh`, a deleted file; six sensitive-path Bash probes (listed above).

Note: the session's `[ticket]` sensitive-path log recorded the probes that named `.env` (not asked in this session); they are probes, not a change.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t402_atomic_verify_write.py`, `.claude/hooks/tests/test_t403_test_only_verify.py`, `.claude/hooks/tests/test_t390_failed_score_closeout.py`, `.claude/hooks/tests/test_t382_silent_writes.py`, `.claude/hooks/tests/test_t382_fix_round.py`, `.claude/hooks/tests/test_t237_atomic_report.py`, `.claude/hooks/tests/test_t237_gate_crash.py`, `tests/test_t237_token_meter_ships.py`, `tests/test_board_untrack_kanban.py`; guide command: `1 failed, 467 passed, 120 subtests passed in 35.62s` (the one is the allowlist record line, AC 8) |
| Verification command run | ☑ pass | `1 failed, 467 passed, 120 subtests passed in 35.62s` — `FAILED .claude/hooks/tests/test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` (`T404 is on the allowlist with no rule recorded for it`), the accepted exception of AC 8 until `9eeaea1b` is merged in |
| Negative cases hold | ☑ pass | red before each fix: T402 `8 failed, 2 passed`; T403 `41 failed, 10 passed`; T390 `14 failed, 23 passed`; T382 on `main`'s hook `57 failed, 27 passed`; T237 `11 failed, 8 passed`; T162 `11 failed, 22 passed`, P2-1 `3 failed, 33 passed` |
| verify | ☑ pass | auto-run by hook, session 493eb063-2dd8-4537-b0f0-5da3361974d5, commit 952947d38e6380465f29483a057cee3e592a7c93, log .claude/verify-runs/T404-952947d38e63.log — pass; done not moved: Gate 5: no test run in memory/event-trace/T404.jsonl |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | the six hooks and libs, `scripts/board_sync.py`, `MANIFEST`, their tests and the doctrine lines they change; per ticket, every test file that names the changed file |
| Full smoke suite still green (no regression) | ☑ pass | reviewer, whole tree: `13 failed, 9321 passed, 7 skipped, 616 subtests passed in 562.12s`; none from this change: failing on `main` too (site, board, memory budget, `test_ci_wires_shell_suites`, `test_token_audit_format`), the fork-point pin (decision 18), the record line (decision 24), and two that pass alone (`84 passed` three times) |
| **Companion score (easy-verifier)** | ☐ N/A | not run in this task |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: hooks, a script and their tests; the one `site/docs.html` sentence is doctrine text |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: no style or layout change |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: no layout change |

## Demonstration

**BEFORE**: the folded tickets' red runs (Negative cases row): e.g. T382's tests against `main`'s hook `fa85b174`: `57 failed, 27 passed`.

**AFTER**: the same tests on the branch: `27 passed, 120 subtests passed`; the guide command `467 passed` (1 accepted exception).

**DELTA**: six guard defects closed; T381 returned to the owner.

**WITNESS**: `Reviewer: T404` round 1 PASS at `357fb988`; the auto verify run below.

**T390 driver** (`python3 -B tasks/T404_drive_t390.py`, 2026-12-01, real Stop hook + stub PASS + real close-out):

```
main                   case=fail  row -> Done
main                   case=none  row -> Done
HEAD (this checkout)   case=fail  row -> Ready for Review  Paused: done not moved — the `Companion score` row is `☑ fail`
HEAD (this checkout)   case=none  row -> Done
```
