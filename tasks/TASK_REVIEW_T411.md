# TASK_REVIEW — T411: `board_sync.py push status` moves the row in local board mode, fails loudly, and knows `closed`

> Sibling of `tasks/TASK_GUIDE_T411.md`. The Evidence rows are filled by the reviewer at Stage 4/5;
> the `verify` row by the auto verify hook only.


## Auto decisions

Mode: auto
1. A local `push status <ID> done` without Gate 5/6 evidence is refused (exit 1, the gaps named, file unchanged), with no force flag — DEBATED: refuse (Advocate 1: refuse, exit 1, name the gaps, no bypass; Advocate 2: keep the refusal, no force flag; Advocate 3: refuse, the smallest safe thing, no new code) ⚠ decided for you — please review
2. `done` calls `auto_closeout.evidence_gaps` only, not `record_gaps` — RULE: tasks/TASK_GUIDE_T411.md:126 "6. **Local `done` checks `evidence_gaps` only, not `record_gaps`** (brain, 2026-12-09, after Stage 4 round 2 finding P2-1)" (the brain's decision, asked after round 1 P2-1; also in the `scripts/board_sync.py` docstring)
3. The state is checked before the board-mode branch, and only `push status` leaves the local no-op — RULE: tasks/TASK_GUIDE_T411.md:122 "validate the state and the ID first in `main()`/`push()`, then branch on board mode"
4. `closed` maps online to `Canceled` unless `status_map` names one — RULE: tasks/TASK_GUIDE_T411.md:124 "add `\"closed\": \"Closed\"` to `STATUS_SECTIONS` and `\"Closed\": \"Canceled\"` to `DEFAULT_BOARD_NAMES`"
5. A write error prints `[board] push status failed: ...; nothing moved` and removes the temp file — RULE: tasks/TASK_GUIDE_T411.md:135 "Atomic write (temp file + `os.replace`) under the same lock as auto close-out; a failure leaves the file unchanged"
6. Two pin tests changed: `test_local_mode_does_nothing` loses its `push status` case, and the stdlib-import pin allows `auto_closeout` and `auto_mode` — RULE: tasks/TASK_GUIDE_T411.md:151 "Pre-existing pin tests | `tests/test_board_push.py::test_local_mode_does_nothing` (narrow, above)."
7. The `Exit codes:` docstring names both no-board-file cases (2: `no project found`; 1: a project with no `PROJECT_KANBAN.md`), not exit 2 alone, because a found project with no board still exits 1 — RULE: PROJECT_KANBAN.md:99 "Back to In Progress 2026-12-09 [ticket] (owner: \"Fix the docstring to say exit 2 for a local push status with no board file\")"; FACT: .claude/hooks/lib/project_root.py:59 "NO_PROJECT = (\"no project found: run this from inside a project that holds PROJECT_KANBAN.md or \""
Checks: tests `python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py tests/test_board_sync_pull.py -q` — 122 passed at 22a69d56 (red first: 21 failed, 3 passed); full suite at 22a69d56 — 2 failed, 9698 passed, both also failing on `main` 2697a53f; reviews: `Reviewer: T411` rounds 1-4 PASS (d38f29ee, f2244da5, c5f1da1f, 22a69d56; the reviewer had no Skill tool and applied both by hand), and the Supervisor's own `code-review` Skill (no P0/P1; P2 docstring exit codes fixed in f2244da5) and `security-review` Skill (no findings) on 9dd09cd8/f2244da5; real run `python3 scripts/board_sync.py push status T411 in-progress` — printed `[board] moved T411 to In Progress` (auto-checked, not /verify)
Memory: memory/decisions.md — T411 entry (`### 2026-12-09 — T411: local push status moves the board row; a local done keeps Gates 5 and 6`); the `memory/MEMORY.md` index line waits for the merge (the merge gate allows no `memory/MEMORY.md` change after the reviewed commit)
Not done: merge (yours); auto verify: ☑ pass (session c73348de-a6f9-469c-ac93-78a4927d91a2, commit e89961756fe5705df279d8b308e90eae04409022, log .claude/verify-runs/T411-e89961756fe5.log)

---
Paused: auto-mode check failed — extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report 85a942efc4ce]
Earlier close-out (reopened 2026-12-09 for the owner's docstring fix, 22a69d56): row moved to Done 2026-12-09 — auto verify pass (session 45ff4552-0872-4535-a6eb-53e440828049, commit e8263abdb97d964fbf1748a3d833b4b1bb92a178); Gates 5 and 6 checked
Closed: row moved to Done 2026-12-09 — auto verify pass (session c73348de-a6f9-469c-ac93-78a4927d91a2, commit e89961756fe5705df279d8b308e90eae04409022); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t411_board_push_local.py` (25 tests) maps to AC 1-8: AC1/2 `test_moves_row_to_top_of_target[in-progress,ready-for-review,closed,done]`, `test_moves_back_to_todo_with_empty_box`, `test_blocked_row_moves_to_in_progress_not_blocked`, `test_lower_case_id_and_crlf_kept`, `test_no_trailing_newline_at_end`, `test_short_id_does_not_match_longer`; AC3 `test_unknown_state_local`, `test_unknown_state_online`; AC4 `test_unknown_id_no_row`, `test_bad_id_pattern`; AC5 `test_online_closed_default_canceled`, `test_online_closed_status_map`; AC6 `test_already_there`; AC7 `test_no_board_file`, `test_missing_target_heading`, `test_id_in_two_rows`; AC8 `test_done_without_evidence_is_refused`, `test_done_gaps_is_the_close_out_check`. Gap: the fail-closed `except` in `done_gaps` and the pass path of `done` (stubbed) are not proved end to end (P2-2). Output: `python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py -q` -> `76 passed in 0.26s` ROUND 2 (head `f2244da5`): P2-2 closed by `test_done_check_that_raises_is_a_refusal` (fail-closed `except`), `test_done_moves_when_the_close_out_check_finds_no_gap` (pass path of `done`, `evidence_gaps` stubbed to `[]`); P2-3 by `test_no_close_out_module_is_a_board_message`; P3-4 by `test_board_not_utf8_is_a_board_message`. File now 29 tests. Output: `python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py tests/test_board_sync_pull.py -q` -> `120 passed in 2.02s`. |
| Verification command run | ☑ pass | reviewer, head `d38f29ee` (tree then `fb559521`): `python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py -q` -> `76 passed in 0.26s` (`........ [100%]`, no failure) ROUND 2, reviewer, head `f2244da5`: `python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py tests/test_board_sync_pull.py -q` -> `120 passed in 2.02s`; `python3 -m pytest tests/ -q -p no:cacheprovider -k "board or kanban or closeout or close_out"` -> `472 passed, 2413 deselected, 6 subtests passed in 16.16s`. |
| Negative cases hold | ☑ pass | Mutation run by the reviewer on `scripts/board_sync.py`; each mutant had `git diff --stat` = `1 file changed, 1 insertion(+), 1 deletion(-)`, was run, then restored with `git checkout -- scripts/board_sync.py` (tree clean after). RED: M1 Gate 5 check removed -> `test_done_without_evidence_is_refused`; M3 2+ rows allowed -> `test_id_in_two_rows`; M4 checkbox kept -> 5 failed (`[closed-~]`, `[done-x]`, `test_moves_back_to_todo_with_empty_box`, ...); M5 state check removed -> `test_unknown_state_local`; M6 already-there removed -> `test_already_there`; M7 insert off by one -> 5 failed; M9 unknown ID exits 0 -> `test_unknown_id_no_row`; M10 no `Closed` default name -> `test_online_closed_default_canceled`; M11 heading check removed -> `test_missing_target_heading`; M13 `closed` out of `STATUS_SECTIONS` -> 7 failed; non-atomic write (`os.replace` -> in-place write) -> `test_lower_case_id_and_crlf_kept`, `test_write_error_is_a_board_message`. SURVIVED: M12 `done_gaps` fails open (`return []` in the `except`) -> 76 passed (P2-2). Prefix-match ID mutant is equivalent: `normalize_task_id` pads (`T11` -> `T011`), so `startswith` cannot over-match. ROUND 2: M12 (`done_gaps` `except` returns `[]`) now RED -> `test_done_check_that_raises_is_a_refusal` (1 failed, 28 passed; output `[board] moved T1 to Done`). New mutants, each 1 line, restored with `git checkout -- scripts/board_sync.py`, tree clean after: M-A `ImportError` dropped from the `main()` except -> `test_no_close_out_module_is_a_board_message` RED; M-B `UnicodeDecodeError` dropped -> `test_board_not_utf8_is_a_board_message` RED; M-C `done` always refused (`if gaps or True`) -> `test_moves_row_to_top_of_target[done-x]` and `test_done_moves_when_the_close_out_check_finds_no_gap` RED; M-D check returns `[]` on failure (variant) -> `test_done_check_that_raises_is_a_refusal` RED. No mutant survives. |
| verify | ☑ pass | auto-run by hook, session c73348de-a6f9-469c-ac93-78a4927d91a2, commit e89961756fe5705df279d8b308e90eae04409022, log .claude/verify-runs/T411-e89961756fe5.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `git diff main...d38f29ee` = 5 files: `scripts/board_sync.py` (+106), `tests/test_t411_board_push_local.py` (new), `tests/test_board_push.py`, `tests/test_board_sync_pull.py`, `PROJECT_KANBAN.md` (T411 row). Callers read: `.claude/hooks/lib/auto_closeout.py` (`_lock`, `evidence_gaps`, `record_gaps`, `load_gate`), `auto_mode.resolve`, the merge gate's `trace_shows_verification` and its Done/Ready-for-Review readers (`pre_bash_block_unsafe_merge.py` 2690-2800). Stale-reference grep for `push status` / `nothing to push` over the repo: no doc, skill, README or site file needs a change. No file outside this set reviewed. |
| Full smoke suite still green (no regression) | ☑ pass | Supervisor, 2026-12-09, at `22a69d56` (the last code commit): `python3 -m pytest tests/ .claude/hooks/tests/ -q -p no:cacheprovider` → `2 failed, 9698 passed, 7 skipped, 679 subtests passed in 561.69s`. Both failures fail the same on `main` 2697a53f (checked in a throwaway worktree): `test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]` and `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`. No new failure. Earlier: `f2244da5` the same 2; reviewer at `d38f29ee` the same 2 + 1 order-dependent |
| **Companion score (easy-verifier)** | ☑ N/A | not run: the `score` skill is optional |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: a CLI script change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: a CLI script change |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: a CLI script change |

---

## Demonstration

**BEFORE** (code of `main` at `2697a53f`, run by the Supervisor 2026-12-09T02:23:17Z on a scratch copy of
`PROJECT_KANBAN.md`, no `.claude/board.json`; captured after commit `269dd5c8` existed, from `git show
2697a53f:scripts/board_sync.py`, because the first capture was not taken before the commit):

```
$ push status T411 in-progress
[board] board mode is local (no board in .claude/board.json); nothing to push
exit 0
$ push status T411 bogus
[board] board mode is local (no board in .claude/board.json); nothing to push
exit 0
$ push status T9999 todo
[board] board mode is local (no board in .claude/board.json); nothing to push
exit 0
$ push status T411 closed
[board] board mode is local (no board in .claude/board.json); nothing to push
exit 0
board unchanged
```

**AFTER** (branch `fix/t411-local-push-status` at `269dd5c8`, same scratch board, same time):

```
$ push status T411 in-progress
[board] moved T411 to In Progress
exit 0
$ push status T411 bogus
[board] status must be one of: todo, in-progress, ready-for-review, done, closed
exit 2
$ push status T9999 todo
[board] no row for T9999 in PROJECT_KANBAN.md; nothing moved
exit 1
$ push status T411 done
[board] T411 not moved to Done (Hard-Stop Gates 5 and 6): Gate 5: no `## Evidence` section
exit 1
$ push status T411 closed
[board] moved T411 to Closed (will not do)
exit 0
453:- [~] **T411** — `board_sync.py push status` moves the r...   (first row under `### Closed (will not do)`, line 452)
```

On the real board of this worktree: `python3 scripts/board_sync.py push status T406 todo` printed
`[board] T406 has 2 rows in PROJECT_KANBAN.md (Ready for Review, Ready for Review); nothing moved` (exit 1),
and `push status T411 in-progress` moved this ticket's own row (commit `269dd5c8`).

**DELTA**: In board mode local, `push status` now moves the ticket's row (including to `closed`), and
an unknown ID or state, a duplicated row or a `done` without evidence fails with a `[board]` message and
a non-zero exit instead of a silent exit 0.

**WITNESS**: `Reviewer: T411` (qa-expert, fresh context, not the implementer), 2026-12-09, in `memory/event-trace/T411.jsonl` (the `Reviewer: T411` Agent call and its Bash calls). It re-ran the AFTER behaviour on scratch boards through `main([...], root=<scratch dir>)`: `push status T411 done` -> `[board] T411 not moved to Done (Hard-Stop Gates 5 and 6): Gate 5: the tests row is not `☑ pass` with pasted output`, exit 1; `push status T411 closed` -> `[board] moved T411 to Closed (will not do)`, exit 0; `push status T411 todo` -> `[board] moved T411 to Todo`, exit 0; the real board file was not touched.

---

## Review findings (Reviewer: T411, commit `d38f29ee`, head `fb559521`)

Verdict: **PASS** (no P0, no P1). `code-review` and `security-review` were applied by hand, to the diff's blast radius: the `Skill` tool was not available in the reviewer's context, so no `Skill` call is in the trace (the auto-mode check's `Paused:` line above says so; the Supervisor must run both skills or accept this).

| # | Sev | Where | Finding | Conf. |
|---|-----|-------|---------|-------|
| 1 | P2 | `scripts/board_sync.py:397-406`, `:450-451` | AC 8 names `evidence_gaps` / `record_gaps`; `done` calls only `evidence_gaps`. So a hand-typed `☑ pass` tests row plus any test run in the trace opens `Done`, with no hook-written verify run record, which auto close-out also demands. The merge gate still needs the verify result at merge, so no gate is loosened, but local `done` is a weaker check than the close-out's. Already named under `Not done:` (the brain decides). Fix: decide it, and state it in the docstring and the guide. | 75 |
| 2 | P2 | `scripts/board_sync.py:403-406`, `tests/test_t411_board_push_local.py:243-262` | The fail-closed `except` in `done_gaps` is untested: mutant `return []` there survives (76 passed). The pass path of `done` is covered only with `done_gaps` stubbed. For a High-risk gate, add a test that makes `load_gate`/`evidence_gaps` raise and expects a refusal, and one that lets `evidence_gaps` return `[]` and expects the move. | 100 |
| 3 | P2 | `scripts/board_sync.py:422` (`import auto_closeout as ac`) | `auto_closeout` imports `fcntl` at module top (`.claude/hooks/lib/auto_closeout.py:40`), and this import sits outside every `try`. Where `fcntl` is missing (native Windows), local `push status` ends in an `ImportError` traceback; before T411 the call was a stdlib no-op. `scripts/verify_trace.py:40-42` guards `fcntl` the same way. Only matters if Windows is a supported host for this script. | 75 |
| 4 | P3 | `scripts/board_sync.py:424` | A `PROJECT_KANBAN.md` that is not UTF-8 ends in a `UnicodeDecodeError` traceback (reproduced: exit 1, file unchanged), not a `[board]` line. `main()` catches only `OSError`. | 100 |
| 5 | P3 | `scripts/board_sync.py:470` | `os.replace` over a symlinked `PROJECT_KANBAN.md` swaps the link for a file. Same as auto close-out's `_write`. By reading, not run. | 50 |
| 6 | P3 | `scripts/board_sync.py:98`, `:450` | `closed` has no gate, and the merge gate ignores rows outside In Progress / Ready for Review, so `push status <ID> closed` clears a held task. Hand-editing the file does the same today (no hook guards `PROJECT_KANBAN.md`), so no new capability; worth a line in the docs. | 75 |

Security notes (`security-review`): no shell, no `eval`, no SQL; the ID reaches only a regex-fullmatch (`task_id_pattern`) and an equality test, and is printed only after that match or via `render.one_line`; the row text is never used as a regex replacement string; the lock path is fixed under `<root>/.claude/hooks/.state/`; write is temp file + `os.replace` under the close-out lock, removed in `finally`. No secret read or printed. The state is validated before the board-mode branch (AC 3 online and local). The `done` check fails closed on any exception.

Acceptance criteria: AC 1-8 each hold against the code and a named test above; AC 8's pass path is stubbed in tests (P2-2).

Smoke suite: see the `Full smoke suite` row.

---

## Stage 4 review, round 2 (Reviewer: T411, commit `f2244da5`, fix diff `d38f29ee..f2244da5`)

Verdict: **PASS** (no P0, no P1). The `Skill` tool was not available in the reviewer's context, so `code-review` and `security-review` were applied by hand to the fix diff (`scripts/board_sync.py` +6/-3, `tests/test_t411_board_push_local.py` +41) and to the unchanged `push_status_local` they sit in. No `Skill` call is in the trace.

Round 1 findings:

| Round 1 | State | Proof |
|---------|-------|-------|
| P2-2 fail-closed `done_gaps` untested | FIXED | `test_done_check_that_raises_is_a_refusal` (`load_gate` raises -> exit 1, `the evidence check failed (RuntimeError)`, file bytes unchanged) and `test_done_moves_when_the_close_out_check_finds_no_gap` (pass path, `[x]` row first under `### Done`). The round 1 mutant `return []` in the `except` (`scripts/board_sync.py:406`) is now RED. |
| P2-3 `import auto_closeout` / `fcntl` traceback | FIXED | `main()` now catches `ImportError` (`scripts/board_sync.py:903-908`): `[board] push status failed: ModuleNotFoundError; nothing moved`, exit 1, file unchanged (`test_no_close_out_module_is_a_board_message`). Local `push status` still cannot work without `fcntl`, but fails with a clean message. |
| P3-4 non-UTF-8 board -> traceback | FIXED | `UnicodeDecodeError` caught the same way, exit 1, bytes unchanged (`test_board_not_utf8_is_a_board_message`). The lock is released by the `with`. |
| P2-1 `record_gaps` not checked | OPEN, by design | Still the brain's decision (`Not done:` line). Not a regression. |
| P3-5 symlinked board, P3-6 `closed` has no gate | OPEN | Unchanged, accepted as P3. |

Round 2 findings:

| # | Sev | Where | Finding | Conf. |
|---|-----|-------|---------|-------|
| 1 | P3 | `scripts/board_sync.py:900-908` | `main()` catches `OSError`, `ImportError`, `UnicodeDecodeError` only. Another unexpected exception inside the move (not the `done` check, which fails closed on `Exception`) still ends in a traceback and exit 1, with the file unchanged because the write is temp + `os.replace`. Safe; only the message differs. No action needed. | 75 |
| 2 | P3 | `memory/decisions.md` (T411 entry) | The entry has not been updated for the round 1 fixes (the `main()` catch list). Cosmetic; its Decision text stays true. | 50 |

AC 1-8 re-checked: each holds against the code and a named test (list in the tests row); AC 8's pass path and fail-closed path are now both tested. Exit-code docstring (`scripts/board_sync.py:63-65`) matches the code: 0 moved or already there, 1 not moved, 2 bad ID or state.

Security (`security-review`, by hand, fix diff): the new `except` prints only `strerror` or the exception type name, never the file text or path content; no shell, no `eval`; the `getattr(exc, 'strerror', None)` read is safe for `UnicodeDecodeError` (no attribute -> type name). The failing-closed `done` check is the only gate and it now has a test per branch. No new input reaches a regex, path or command.

Smoke suite: the full run was not repeated in round 2 (10+ minutes). The round 1 `Full smoke suite` row stands for code `d38f29ee`; the fix diff touches `scripts/board_sync.py` (docstring and one `except` line) and one test file, and the board-related subset passes (`472 passed`). The row stays unticked for the Supervisor.

---

## Stage 4 review, round 3 (Reviewer: T411, commit `c5f1da1f`, fix diff `f2244da5..c5f1da1f`)

Verdict: **PASS** (no P0, P1, P2). The `Skill` tool was not available in the reviewer's context, so `code-review` and `security-review` were applied by hand to the diff. No `Skill` call is in the trace.

Scope: `git diff f2244da5 c5f1da1f --stat` = `scripts/board_sync.py` (+3/-1, docstring lines inside the module docstring), `tasks/TASK_GUIDE_T411.md` (+1, decision 6), `tasks/TASK_REVIEW_T411.md` (round 2 notes). `git diff f2244da5 c5f1da1f -- scripts/` shows only docstring lines changed; `python3 -c "import ast; ast.parse(...)"` -> `syntax-ok`. No behaviour change.

Text against code:
- `scripts/board_sync.py:401-410` `done_gaps` calls `ac.evidence_gaps(...)` only; it never calls `ac.record_gaps`. The docstring ("`evidence_gaps`, passes; not its `record_gaps`") and guide decision 6 match the code.
- `record_gaps(gate, root, task_id, tasks_dir, head, session)` (`.claude/hooks/lib/auto_closeout.py:184`) needs a verify run head and session. A CLI call has neither, so the reason given is true. Its caller `auto_closeout.py:322` is the hook's own flow.
- The merge gate keeps its own demand for the hook-written verify result (`.claude/hooks/pre_bash_block_unsafe_merge.py:556` `has_filled_verify_row`, the `auto-run by hook` rule). So skipping `record_gaps` in a local `done` does not let a merge pass without verify. Gate 5 (tests row `☑ pass` with output) and Gate 6 (UI rows) stay enforced by `evidence_gaps`.
- Decision 6 is dated 2026-12-09 and credited to the brain, as the delegated owner decision.

Findings:

| # | Sev | Where | Finding | Conf. |
|---|-----|-------|---------|-------|
| 1 | P3 | `tasks/TASK_GUIDE_T411.md:72` (AC 8) | The AC 8 cell still reads `evidence_gaps` / `record_gaps`; decision 6 (line 126) narrows it to `evidence_gaps`. A reader of the table alone sees the wider rule. Decision 6 says "AC 8's `/ record_gaps` is read as this", so the link is stated; optional follow-up: edit the cell. | 70 |
| 2 | P3 | `scripts/board_sync.py:54-59` | The docstring sentence is one long run-on (about 6 lines) and wraps unevenly ("... hook-written verify) and exits non-zero on an unknown"). Correct, only hard to read. | 60 |

Round 1 P2-1 (`record_gaps` not checked): CLOSED by decision (guide decision 6, docstring). Round 1 and 2 P3 items (symlinked board, `closed` has no gate, `main()` except list, `decisions.md` entry) are unchanged and still accepted.

Security (`security-review`, by hand): the diff adds no executable line. The decision lowers no gate that the merge gate does not itself keep: a hand-moved `Done` row was already possible, and the local `done` still fails closed on any error in `evidence_gaps` (`board_sync.py:409-410`). No new input, path, regex or command.

Tests run (reviewer, head `c5f1da1f`):

```
$ python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py tests/test_board_sync_pull.py -q -p no:cacheprovider
........................................................................ [ 60%]
................................................                         [100%]
120 passed in 1.93s
```

Smoke suite: not repeated (docstring and guide text only; no code line changed). The round 1 `Full smoke suite` row stands and stays unticked for the Supervisor.

## Stage 4 review, round 4 (Reviewer: T411, commit `22a69d56`, fix diff `c5f1da1f..22a69d56`)

Verdict: **PASS** (no P0, P1, P2). The `Skill` tool was not available in the reviewer's context, so `code-review` and `security-review` were applied by hand to the diff. No `Skill` call is in the trace.

Scope: `git diff c5f1da1f 22a69d56 --stat -- scripts .claude` = `scripts/board_sync.py` only (+6/-2). The changed lines are all inside the module docstring (`scripts/board_sync.py:65-71`, the `Exit codes:` paragraph). `.claude/` is untouched. The two new tests are `tests/test_t411_board_push_local.py:330` and `:336`. No executable line changed.

Text against code:
- "no folder at or above the cwd holds `PROJECT_KANBAN.md` or `.claude/board.json` and no other project is known (a plugin install) ... `no project found` and exits 2": `script_project_root()` (`.claude/hooks/lib/project_root.py`) returns the `$CLAUDE_PROJECT_DIR` directory if set, else the nearest folder at or above the cwd with `is_kit_project`, else `fallback`, which is `None` when `is_plugin_folder(_FILE_ROOT)` is true. `main()` (`scripts/board_sync.py:888`) prints `NO_PROJECT` and returns 2 when `root is None`, before `load_config` and before any `push` check. True. Real run: in an empty temp dir, with `CLAUDE_PROJECT_DIR` unset, `python3 scripts/board_sync.py push status T1 todo` printed `no project found: ...` and `exit=2`.
- "a project found by `$CLAUDE_PROJECT_DIR`, `.claude/board.json` or a `setup.sh` install that has no `PROJECT_KANBAN.md`: exit 1": `push_status_local` (`scripts/board_sync.py:423-426`) prints `no PROJECT_KANBAN.md in this project; nothing moved` and returns 1. Real run: a temp dir with `.claude/board.json` = `{}` and no kanban gave that message and `exit=1`. True for a local-mode project. Wording gap: see finding 1.
- The removed phrase "no board file or heading" is now "no heading", because the no-board-file case moved to its own sentence. Matches the code (`:455` heading count returns 1).
- Order in `main()`: no project (2) -> unusable config (2) -> bad state (2) -> local move (`push_status_local`: bad ID 2, no file 1, ...). The docstring's "2 a bad ID or state" and "the script stops first" agree with this order.

Findings:

| # | Sev | Where | Finding | Conf. |
|---|-----|-------|---------|-------|
| 1 | P3 | `scripts/board_sync.py:70-71` | The text says a project "found by `.claude/board.json` ... that has no `PROJECT_KANBAN.md`: exit 1". That holds only when `.claude/board.json` has no `board` key (local mode). With a `board` key (online mode), `push status` goes to the online path and does not read `PROJECT_KANBAN.md`. An unusable `board.json` exits 2 before this. Optional wording fix; no behaviour affected. | 65 |
| 2 | P3 | `tests/test_t411_board_push_local.py:336-339` | `test_docstring_names_both_no_board_exit_codes` checks three substrings (`no project found`, `exits 2`, `` `PROJECT_KANBAN.md`: exit 1``). It cannot tell that "exit 1" belongs to the no-board-file case or that "exits 2" belongs to the no-project case. It does fail on edits to the phrases (see mutations). A docstring pin test is weak by nature; accepted. | 60 |

Earlier P3 items (rounds 1-3) are unchanged and still accepted.

Security (`security-review`, by hand): the diff adds no executable line, so no new input, path, regex, command or file write. The new test sets `sync.ROOT` through `monkeypatch`, which restores it after the test. The `NO_PROJECT` text names no path and no secret. No finding.

Tests run (reviewer, head `22a69d56`):

```
$ python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py tests/test_board_sync_pull.py -q
........................................................................ [ 59%]
..................................................                       [100%]
122 passed in 1.72s
```

Mutations (each restored with `git checkout -- scripts/board_sync.py`; `git status --short` empty after):
- `return 2` after `print(NO_PROJECT ...)` changed to `return 1`: `1 failed, 30 passed`, `FAILED tests/test_t411_board_push_local.py::test_no_project_at_all_exits_2`.
- docstring `` `PROJECT_KANBAN.md`: exit 1. `` changed to `exit 3.`: `1 failed, 30 passed`, `FAILED ...::test_docstring_names_both_no_board_exit_codes`.
- docstring `stops first with `no project found` and exits 2` changed to `stops first and exits 2`: `1 failed, 30 passed`, `FAILED ...::test_docstring_names_both_no_board_exit_codes`.

Both new tests can fail. Smoke suite: not repeated (docstring and two tests only). The round 1 `Full smoke suite` row stands and stays unticked for the Supervisor.

## Supervisor's Stage 4 skills, 2026-12-09

- `code-review` (Skill, on `main...9dd09cd8`): no P0/P1. P2 `scripts/board_sync.py:63` the `Exit codes:` line did not cover local `push status` — fixed in `f2244da5`. P2 `record_gaps` (round 1 P2-1) — settled by the brain (guide decision 6). P3 symlinked board and ungated `closed` — accepted, as in round 1. Lane: `C2, 4 files, 440 lines, FITS; unpredicted: tests/test_board_sync_pull.py` (the stdlib pin, covered by the guide's pin-test row).
- `security-review` (Skill, scan of `git diff main...HEAD -- scripts/board_sync.py`): no findings at confidence ≥ 7. Leads checked: a Gate 5/6 bypass via `closed`/`todo` (no new capability: a hand edit does the same; Closed is not Done), a minimal-track downgrade via row text (needs a board edit), path traversal via the ID (pattern fullmatch + `PATH_SAFE_ID`), `load_gate` exec (fixed trusted path, unchanged), symlink/temp file (theoretical), fail-closed paths, secrets (none read), shell/deserialization (none).
