# TASK_REVIEW — T386: Tests that read live state, or race the hook, fail now and then

> Sibling of `tasks/TASK_GUIDE_T386.md`. Filled at Stage 4/5.

---

## Auto decisions

Mode: auto
1. The truncate-then-write race in the hook's `write_row` is not fixed here; the test poll waits through it, and the hook fix goes to a follow-up ticket — FACT: `tasks/TASK_GUIDE_T386.md:38 "- Any hook code under `.claude/hooks/` other than its `tests/` folder."`
2. One shared module `tests/cwd_guard.py`, loaded by `tests/conftest.py` and `.claude/hooks/tests/conftest.py` — FACT: `tasks/TASK_REVIEW_T385.md:62 "Put the guard where both directories get it (a root `conftest.py`, or the same fixture in the hooks conftest)."`
3. A second, module-scoped autouse guard catches wider scopes — FACT: `tasks/TASK_REVIEW_T385.md:61 "Add a second autouse guard with `scope=\"module\"` and the same body."`
4. A guard that starts in a deleted directory moves to the root first, so the victim runs in place — FACT: `tasks/TASK_GUIDE_T386.md:68 "A guard reads a deleted working directory as \"changed\" and restores it, instead of erroring on the next test"`
5. Review round 1 P2-1 and P2-2 are fixed in this task, not deferred: `_wait_row` reads once per poll and parses that read; the guard docstring names what it does not catch — FACT: `tasks/TASK_REVIEW_T386.md:87 "**P2-1: `_wait_row` still has a small race (`tests/test_auto_verify.py:226-236`).**"`
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_cwd_guard_t386.py tests/test_cwd_guard_t385.py .claude/hooks/tests/test_bugfix_evidence_parity.py .claude/hooks/tests/test_auto_verify_skip_pass.py tests/test_auto_verify.py` — 494 passed (fix round 1); reviews `Reviewer: T386` round 1 PASS at `1e46f6f5`, Supervisor `code-review` no P0-P3, Supervisor `security-review` no HIGH or MEDIUM; round 2 pending; real run: full suite `.claude/hooks/tests tests` — `9 failed, 8958 passed, 7 skipped` (round 1; the 8 that fail on `main` plus one caused by an edit during the run) (auto-checked, not /verify)
Memory: nothing new
Not done: merge (yours); auto verify: running; the hook's `write_row` race is T402 (registered on `main` at `aadc3b90`)
Note: the active-task state file was not written (the permission check refused it earlier this session), so `memory/event-trace/T386.jsonl` holds no test run.

---
Paused: auto-mode check failed — no test run in memory/event-trace/T386.jsonl — write /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T386" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop [report 9b7243042623]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_cwd_guard_t386.py` (AC 2-5), `.claude/hooks/tests/test_bugfix_evidence_parity.py::test_t386_ac1_a_parked_worktree_report_is_not_read_by_the_sandbox` (AC 1); `494 passed in 113.32s` (guide verification command, fix round 1) |
| Verification command run | ☑ pass | `python3 -m pytest -q -p no:cacheprovider tests/test_cwd_guard_t386.py tests/test_cwd_guard_t385.py .claude/hooks/tests/test_bugfix_evidence_parity.py .claude/hooks/tests/test_auto_verify_skip_pass.py tests/test_auto_verify.py` → `494 passed in 113.32s`; reviewer round 2 `494 passed in 113.54s` |
| Negative cases hold | ☑ pass | mutations: sandbox swap removed → `6 failed`; module guard a no-op → `5 failed, 1 passed`; hooks conftest without the guard → `2 failed`; old `_wait_row` → `2 failed`; round 1 `_wait_row` against the cut-off-row test → `1 failed` |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | the 7 changed test files and their callers (`test_auto_verify_skip_pass.py` via `tav._wait_row`); `lane: C2, 7 files, 294 lines, FITS` |
| Full smoke suite still green (no regression) | ☑ pass | `.claude/hooks/tests tests`: reviewer round 1 `8 failed, 8959 passed`; the same 8 fail on `main` (memory budget ×5, merge-gate allowlist, `test_site_story`, `test_site_visual_first`); before T386, `test_bugfix_evidence_parity.py` gave `5 failed` while any ticket was parked |
| **Companion score (easy-verifier)** | ☑ N/A | not run: optional (`docs/claude-md/pipeline-stages.md` Stage 4, 4a) |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: test files only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: test files only |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: test files only |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE** (main `4e98afaa`, 2026-11-29, before any T386 commit): `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_bugfix_evidence_parity.py` → `5 failed in 4.49s`

**AFTER** (branch `8b67ebf3`): the same file → passes with tickets parked (`6 passed` in the verification run); `_wait_row` waits through an empty or cut-off review file

**DELTA**: the suite gives the same result whatever tickets are parked, and a test that leaves the working directory changed fails itself in both test folders.

**WITNESS**: [who ran it and when — derived from `memory/event-trace/Txxx.jsonl`, never the
implementing agent alone]

---

## Review findings, round 1

Reviewer: fresh context, from the repo only. Diff: `main...1e46f6f53368bf065a2427b1f3f08f0e64f0c6ed` (8 files, tests only; no `.claude/hooks/*.py`, no `settings*.json`). Skills: code-review, security-review (Risk Medium), bounded to the blast radius: `tests/cwd_guard.py`, both `conftest.py` files, `GateSandbox`, `_row`/`_wait_row` and their callers (`test_auto_verify_skip_pass.py`, `test_auto_verify_shell_suites_t368.py`).

**Verdict: PASS** (no P0 or P1; two P2 and two P3, none blocks the merge).

### Evidence I ran

- Verification command: `493 passed in 113.02s`.
- Whole suite (`python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests`): `8 failed, 8959 passed, 7 skipped`. The same 8 fail on `main` run from `git archive main` (`test_memory_channel_and_budget.py` x4, `test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate`, `test_token_audit_format.py::test_memory_md_hot_tier_stays_within_char_budget`, `test_site_story.py`, `test_site_visual_first.py`): `8 failed, 118 passed`. Not caused by T386, no regression.
- `.claude/hooks/tests/test_bugfix_evidence_parity.py` run alone from `/tmp`: `6 passed`.
- Mutations in a scratch copy of the commit (each turns the new tests red, so each condition has a test that fails without it):
  - drop the `worktree_tasks_dirs = lambda: []` swap: `test_t386_ac1_...` fails (`1 failed, 5 passed`);
  - restore the old `_wait_row`: both `test_ac2_*` fail (`2 failed`);
  - drop the module guard from `tests/conftest.py`: `5 failed, 6 passed` (setUpClass, setup_module, teardown_module, module fixture, module fixture teardown).
- Probe: a class-scoped autouse fixture that does `os.chdir("/")` is caught by the module guard (`this module left the working directory changed (/)`), and a fixture that restores its own directory passes.

### Acceptance Criteria

| AC | Result | Basis |
|----|--------|-------|
| 1 parity sandbox swaps and restores `worktree_tasks_dirs` | pass | `GateSandbox` saves it in `_saved`, restores in `cleanup`; the new test puts a parked report in a fake worktree and fails when the swap is removed |
| 2 poll waits through a no-row file, still fails at deadline | pass | `test_ac2_wait_row_waits_through_a_file_with_no_row_yet` and `..._still_fails_when_the_row_never_comes` |
| 3 wider scopes fail and the directory is put back | pass | 5 parametrized cases plus the `monkeypatch.chdir` negative case; next module runs in place |
| 4 same guard in `.claude/hooks/tests` | pass | `test_ac4_a_hooks_test_that_leaves_the_directory_changed_fails` builds the folder layout and fails the offender |
| 5 deleted directory read as changed and restored | pass | `test_ac5_...`: `2 passed, 1 error`, the victim runs in the root |

### Findings

**P2-1: `_wait_row` still has a small race (`tests/test_auto_verify.py:226-236`).** It calls `_rows()` (read 1), then `_row()` (read 2, and it asserts `len(rows) == 1`). If the hook truncates the file between the two reads, `_row` raises `assert 0 == 1` again, the exact error T386 set out to remove. The window is smaller than before but not closed. Fix: read once, e.g. `rows = _rows(...)`, and parse that same `rows[0]` (split `_row` into a parse helper). The same read can also catch a row cut off mid-line (`cells[2]` raises `IndexError`); handle with the same single read plus a cell-count check. The `test_ac2_*` tests do not cover this, because they wait on a file that is empty for the whole poll.

**P2-2: the guard does not cover class-scope and session-scope setup fully.** A module-scope check catches a class-scope offender only at module end (the error lands on the last test of the module, as probed), and a session-scoped fixture that changes directory before the first module guard becomes the new baseline and is never flagged. Neither is in the AC list, and the module docstring names only module scope, so this is a note for the follow-up (T385 review case F, import-time chdir, is already on the cut list). Suggest one sentence in `tests/cwd_guard.py` stating that session-scope is out of reach.

**P3-1: `test_ac4_the_hooks_tests_load_the_same_guard` is a text grep** (`"cwd_guard" in text`). The functional test next to it already proves the behaviour; this one only breaks on a rename. Drop it or keep it as a cheap tripwire.

**P3-2: `.claude/hooks/tests/conftest.py` uses `sys.path.append` of `tests/`, while `tests/conftest.py` uses `insert(0, ...)`.** Both work today (the only duplicate basename is `conftest.py`, which pytest handles, and the combined run shows no import mismatch). Note only: if a future file name appears in both folders, `append` makes the hooks copy win in the hooks run.

### Security review (Risk Medium)

No finding. Test code only. Subprocesses use list arguments with no shell; all writes go to `tmp_path`/`tempfile.mkdtemp` (the `mkdtemp` folders the offender probes create are left in the system temp folder; harmless). No secrets, network, or privilege change. The `GateSandbox` change reduces exposure: tests no longer read real sibling worktree review files. The `.claude/hooks/` code and `settings*.json` are untouched, as the guide requires. The truncate-then-write race in `write_row` stays a hook defect and the follow-up ticket the guide names must exist before this row closes.

### Notes for the Supervisor

- The review file carries the `Paused: auto-mode check failed` line from the author run; the trace has no test run under T386 until the author or the verify run fixes that. Not a code finding.
- The Evidence table is still unfilled (this review does not fill it).

---

## Review findings, round 2

Reviewer: fresh context, from the repo only. Diff: `main...8b67ebf3a93e8c53a88115825fa9e0aa6d663be7`; the fix round is `3cd1376d..8b67ebf3` (3 files: `tests/cwd_guard.py` docstring, `tests/test_auto_verify.py`, `tests/test_cwd_guard_t386.py`; tests and a docstring only, no `.claude/hooks/*.py`, no `settings*.json`). Skills: code-review, security-review (Risk Medium), bounded to the fix round and the files it touches.

**Verdict: PASS** (no P0, P1 or P2; one P3).

### Evidence I ran

- Verification command (`python3 -m pytest -q -p no:cacheprovider tests/test_cwd_guard_t386.py tests/test_cwd_guard_t385.py .claude/hooks/tests/test_bugfix_evidence_parity.py .claude/hooks/tests/test_auto_verify_skip_pass.py tests/test_auto_verify.py`): `494 passed in 113.54s`.
- Mutation: I put the two-read `_wait_row` back in `tests/test_auto_verify.py` (`git diff --stat`: 1 file, 4 insertions, 4 deletions). The new `test_ac2_wait_row_waits_through_a_row_cut_off_mid_line` then fails (`TypeError` at `tests/test_auto_verify.py:237`; `1 failed, 11 passed`). I reverted with `git checkout`; the worktree is clean. So the new test fails without the fix.

### Round 1 findings

| Finding | Result | Basis |
|---------|--------|-------|
| P2-1 `_wait_row` race (two reads) | fixed | `_wait_row` reads once per poll (`rows = _rows(...)`) and parses that same `rows[0]` through `_cells`. `_cells` returns `None` for fewer than 3 cells, so a row cut off mid-line (`| verify | ☑ pa`) is "not written yet", not an `IndexError`. `_row` keeps its `assert len(rows) == 1` for direct callers. |
| P2-2 guard limits not stated | fixed | The `tests/cwd_guard.py` docstring now says a class-scoped offender is caught at the end of its module, and that a session-scoped fixture that moves, and a chdir at import time, are not caught. The text matches what round 1 probed. |
| P3-1 grep test | open, accepted | A cheap tripwire; not a defect. |
| P3-2 `append` vs `insert(0)` in conftest | open, accepted | Note only; no duplicate basename today. |

### Findings

**P3-1: the cut-off-row test cuts the row before the notes cell.** `"| verify | ☑ pa"` leaves 2 cells, so it tests the "fewer than 3 cells" path only. A row cut off inside the notes cell after the text `auto-run by hook` (for example `| verify | ☑ pass | auto-run by hook, sess`) would pass the `in` check and `_wait_row` would return a shortened notes string. The callers read the result and the marker text, not the full notes, so no current test is wrong; it is a theoretical gap. Optional: require the trailing `|` of the row before it counts. No change needed to merge.

### Security review (Risk Medium)

No finding. The fix round changes a docstring and test code. No new subprocess, shell, network, secret, or write outside `tmp_path`. The `.claude/hooks/` code and `settings*.json` stay untouched, as the guide requires.

### Notes for the Supervisor

- The hook-side truncate-then-write race in `write_row` stays out of scope; the follow-up ticket the guide names must exist before this row closes (as in round 1).
- The `Paused: auto-mode check failed` line and the unfilled Evidence table are unchanged from round 1; this review fills neither.
