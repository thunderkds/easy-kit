# TASK_GUIDE — T423: Verify run — a test-only SKIP gets a real verdict, the run leaves no stray file, a blocked run retries with one command
**Date**: 2026-12-14
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: implementer (the Supervisor codes; Gate 1)
**Agent guide**: `agents/implementer.md`
**Analysis model**: Fable (`claude-fable-5-2`), for every `Reviewer: T423` spawn
**Parent**: T415 (split by the owner, 2026-12-14: "Sub-tickets T422-T425"). Plan: `docs/brainstorming/BRAINSTORMING_LOG_T415.md` on `feat/t415-full-automation` (`9724aa2e`), Item 1 (option 1-A) and Item 4 (options 4-A, 4-E).
**Branch / worktree**: `feat/t423-verify-run` in `../wt-T423`, based on `upgrading` (`210c059a`, T422 merged). Merge target: `upgrading` only, never `main`.

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`); read `memory/MEMORY.md` in full only if your work reaches what the slice misses
3. Read this file completely
4. Read `agents/implementer.md` (or `agents/reviewer.md` for a reviewer)
5. Apply the C2 process from the Complexity matrix in your role guide
6. Read `memory/codebase-map.md`
7. Read the T415 analysis, sections 0, Item 1, Item 4: `git -C ../wt-T415 show feat/t415-full-automation:docs/brainstorming/BRAINSTORMING_LOG_T415.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

From the owner's T415 items (2026-12-12), slice 2:
- **Item 1:** "A test-only change gets a real verify verdict (run the tests), not SKIP written as blocked."
- **Item 4:** "Verify leaves no file that breaks the next run (a stray untracked `skills/verify/` gave "blocked (no single verdict line)" twice), and a blocked run restarts without a hand reset of the row."
- **E4:** a usage-limit `blocked` verify needed the hand reset of `tracks.md` "One retry after `blocked` (T306)" (row reset, commit, log delete). Seen again on T422 (2026-12-14: two blocked runs, the 4 hand steps between them).

**Hard rule (owner):** "No check may be removed or weakened: a hook may stop asking a person (item 4), but it must still refuse when review, verify or tests have not passed."

**Owner leave:** "Allow for T413-T415" for `.claude/hooks/` and `.claude/settings*.json`, extended by the owner on 2026-12-14 to T422-T425, for those tickets only. T422 already added T423 to `OWNER_ALLOWED_HOOK_TASKS` (`tests/test_t356_middle_track.py:108`). T423 does not change the merge gate (`.claude/hooks/pre_bash_block_unsafe_merge.py`), so it needs no `AUTHORISED_TASKS` entry (`.claude/hooks/tests/merge_gate_guard.py`).

**Pins this ticket moves (the owner's items replace them; say so in each test's docstring):**
- `.claude/hooks/tests/test_t403_test_only_verify.py` `test_ac3_a_skip_on_a_test_only_branch_stays_blocked` (the owner's rule A of 2026-11-30, "a SKIP on it is `blocked`, never a pass"): item 1 of 2026-12-12 replaces "blocked" with "the hook runs the tests". The model's SKIP itself is still never a pass.
- `tests/test_t306_admin_retry_blocked.py` AC 2 needles and the 4th `POINTERS` entry (the 4 hand steps): item 4 replaces them with `--retry <ID>`. T306's rule stays: one retry, on `blocked` only; a second `blocked` goes to the user's `/verify`; never a third run.
- `.claude/hooks/tests/test_auto_verify_skip_pass.py` `OUTSIDE` loses `tests/conftest.py` (a docs + test-only SKIP now gets the hook's test run; item 1), and `tests/test_auto_verify.py` `test_t189_ac6` gains the read-only `ls-files` in its allowed git subcommands (item 4's file listing).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] The analysis maps items 1 and 4 to code with path:line (BRAINSTORMING_LOG_T415.md, Item 1, Item 4)
- [ ] Each change below names its red test
- [ ] Each change states the refusal it keeps; none removes a refusal for unreviewed, unverified or untested code

---

## Dependencies & Reachability

- Builds on T289 (`skip-pass`, `record_confirms_pass`), T403 (`test_only_change`, `test_run_commands`), T306 (one retry), T372 (start stamp), T410 (`own_start`, records under the main checkout), T402 (`replace_text`).
- Reachable by the Stop entry and the Supervisor's `python3 .claude/hooks/stop_auto_verify.py --start <ID>` (and the new `--retry <ID>`); the merge gate (`.claude/hooks/pre_bash_block_unsafe_merge.py`) and the close-out (`.claude/hooks/lib/auto_closeout.py`) read the run record through `verify_record.record_confirms_pass`.

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to |
|---|----------------------|-----------|
| 1 | A branch whose every changed file is a test path or docs-only (`vr.test_only_change` non-empty), answered with a lone SKIP: the hook runs each `vr.test_run_commands` command itself, plus each test file that names a changed test `.py` module, found with a read-only `git grep` on the commit (a found test file, `test_*.py` or `*_test.py`, runs alone and is searched in turn; a `conftest.py` runs its folder; a helper is searched in turn, an `__init__.py` runs its package folder and is searched by its package name; reviews R8-1 and R9-1; Known gap (owner Q205, ⚠ decided for you): the search reads import words in `*.py` files under the test folders only. A module that pytest loads from its configuration (`-p`, `pytest_plugins`), a module imported by a name built at run time, an import through a file outside the test folders, and an import spelled with other Unicode letters that Python folds to the same name (review R10-3) are not found, so those importers do not run; a package named like a common word can reach the 100-module limit, and the run then ends `blocked`; any other found file (a helper) runs alone, and its exit 5 (no tests collected) is not a fail (R10-1, R11-1); any symlink or submodule in the test folders is `blocked` (R10-2, R11-2).; a git failure is `blocked`; reviews R6-1 and R7-1, owner Q200 option 1 and Q201 "importer files only") (argv, no shell, cwd = the checkout, inside the run's time limit, output to the run log). Every exit 0: row `☑ pass`, record verdict `tests-pass` with `base`. Any non-zero exit: `☑ fail`, record `fail`. A command that cannot start or times out, no pytest for the hook's interpreter (Debate, decision 8), or a checkout that is not the commit (an uncommitted tracked change in content or file mode other than the result file, a hidden index flag, any untracked file, any ignored file outside `__pycache__` and `.claude/hooks/.state/` (a direct-child `memory/event-trace/*.jsonl` or `.claude/verify-runs/*.log` excepted), or a created file that could not be moved, a folder the index does not hold, or a git setting under which git can miss a change (`core.fileMode=false`, `core.trustctime=false`, `core.checkStat=minimal`, `core.fsmonitor`); review R1-1, R2-1, R2-2, R2-5, round 3 leads, decision 20, round 4): `☐ blocked`, and nothing runs | item 1 |
| 2 | A `tests-pass` record counts as a pass only when git still backs it (`vr.record_confirms_pass`): full-hash `base`, an ancestor of the record's commit and of the default branch, and the `base..commit` change is test-only (every path a test path or docs-only, one at least a test path). The gate and the close-out read it only through that check. A SKIP on a branch with one runtime file stays `blocked`; a model PASS or FAIL is read as today | item 1, hard rule |
| 3 | After a run, every untracked file the run created in the checkout (`git ls-files --others --exclude-standard -z`, after minus before; review R1-12) is moved, never deleted, to `<main checkout>/.claude/verify-runs/<log name>.created/<same path>` and named in the run log; `git status` then shows no new `??` path. An untracked `skills/verify*` or `.claude/commands/verify*` present before the call is moved the same way first. Untracked files present before the run (other than those) are left. The hook issues no writing git command | item 4 |
| 4 | `--retry <ID>` starts one run only when the task is at Ready for Review (same checks as `--start`, own worktree included) and its result is the hook's own `blocked` row or `verify:` line (`auto-run by hook`, `☐ blocked`, `vr.same_code` with the head). The lock is an exclusive log `<ID>-<blocked sha12>.retry.log`: a second `--retry` for the same blocked code starts nothing (exit 1). On a `fail`, a `pass`, a row the user filled, the unwritten row, inside an auto verify run: nothing starts, exit 1. Not exactly one ID: usage, exit 2 | item 4, E4 |
| 5 | `docs/claude-md/tracks.md` `### Admin tag`: the one retry is `--retry <ID>`, with no row reset, commit or log delete; the rest of T306 stays (once; on `blocked` only; a second `blocked`: merge nothing, ask for the user's `/verify <ID>`; never a third run). `### Auto verify (Stop hook)` names the test-only run and the moved files. The moved pins (above) are updated, every other pin passes | items 1, 4 |
| 6 | Kept: only the hook writes a pass; a `fail` is never retried; the Stop hook never re-runs a `blocked` result for the same code; a user-filled row is never started over or overwritten; the merge gate file is not changed | hard rule |
| 7 | Full suite passes (known board-reading failure `test_find_kanban_section_on_real_current_board` excepted) | regression |

---

## Evaluation & Acceptance

### Success Criteria

| # | Given | Expect | How |
|---|-------|--------|-----|
| 1 | test-only branch, stub `claude` answers SKIP, the changed test passes | row `☑ pass`, record `tests-pass` (red today: `☐ blocked`) | test |
| 2 | the same with a failing test | row `☑ fail`, record `fail` (red today: `☐ blocked`) | test |
| 3 | a `tests-pass` record whose `base..commit` holds a runtime file | `record_confirms_pass` False; the gate refuses the merge | test |
| 4 | stub `claude` creates `skills/verify/SKILL.md` and `junk.txt` | both under `.created/`, `git status` clean of them (red today: both `??`) | test |
| 5 | blocked run, then `--retry`; a second `--retry` | one new run, row rewritten; the second starts nothing (red today: `--retry` is not a command) | test |

### Verification Command (exact, runnable)

```bash
python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py
```

### Evidence

> **Moved.** See tasks/TASK_REVIEW_T423.md.

## Demonstration

See `tasks/TASK_REVIEW_T423.md` (BEFORE: the red runs of the new tests against the hook at `210c059a`).

---

## UI / Design Acceptance Criteria

N/A: no UI component (hook, library, tests and docs only).

---

## Approach

From the analysis (options 1-A, 4-A, 4-E):

1. **Test-only SKIP (1-A).** In `run()`: verdict `skip` and `vr.test_only_change(checkout, head)` non-empty → `run_tests(checkout, commands)`; else `settle_skip` as today (docs-only `skip-pass`, else `blocked`). `vr.TESTS_PASS = "tests-pass"` joins `VERDICTS` and `RESULT_CELL` (`☑ pass`); `row_cells` / `record_line` say `tests run by hook (<commands>) — pass`. `record_confirms_pass` gains the `tests-pass` branch (same ancestor checks as `skip-pass`, test-only diff). `auto_closeout.record_gaps` accepts `tests-pass` (then the gate's own check, as for `skip-pass`).
2. **Moved-out files (4-A).** `untracked(checkout)` before the call (pre-flight move of a stray `skills/verify*` / `.claude/commands/verify*`) and after the run (and after the test run); `move_created(...)` with `os.makedirs` + `os.replace` (fallback `shutil.move`), each path checked to stay inside the checkout and the destination; a taken destination gets a `.1`, `.2` suffix; parents the move emptied are removed with `os.rmdir` (empty folders only).
3. **`--retry` (4-E).** `start_one(task_id, retry=False)`: with `retry`, `due` is replaced by `retry_due` (the hook's own blocked result for the same code), and `start()` takes the log name `<ID>-<blocked sha12>.retry.log`. The argv check at the top and `main()` accept `--retry` like `--start`.
4. **Tests:** `.claude/hooks/tests/test_t423_verify_run.py`, with the fixtures of `test_t403_test_only_verify.py` / `test_auto_verify.py` (stub `claude` on PATH).
5. **Docs:** `docs/claude-md/tracks.md` `### Admin tag` (retry) and `### Auto verify (Stop hook)`; the hook's docstring; `templates/` only if their slot text names the hand steps.

### Cut list

4-B (tool limits on the headless run) · 4-C (throwaway worktree) · 4-F (`--start` retries by itself) · 1-B (never call `claude` for a test-only branch) · a retry for a `fail`.

---

## Edge Cases

1. The test run itself creates untracked files: the hook runs pytest with `-p no:cacheprovider`, so it writes no `.pytest_cache/`; one from before is trusted (owner, R4-1); anything else is moved like the model's, and a folder the move emptied that was not there before the call is removed (owner, R4-2).
2. A test-only branch that deletes a test: the whole dir runs (`test_run_commands`), as T403.
3. The blocked row is committed between the blocked run and `--retry`: the head differs only in the report, `same_code` holds, the lock is named by the blocked commit, so still one retry.
4. A live session writes a new untracked file in the same worktree during the run: it is moved, not lost, and the log names it.
5. Two `--retry` calls at once: the exclusive create of the `.retry.log` lets one start.

---

## Questions Log

- 2026-12-14 Q (Supervisor to owner, T415): split; item 6; item 5 scope. A (owner): "Sub-tickets T422-T425 (Recommended)"; "Resolver script (Recommended)"; "Default branch only (Recommended)".
- 2026-12-14 (owner): hook leave extended to T422-T425, for those tickets only.
- 2026-12-14 (owner): "Start T423 now by the normal flow, merging into upgrading only."
- 2026-12-14 DEBATE The hook's test run: which `python3`, and what when pytest is missing? → `sys.executable`, and `blocked` when it cannot import pytest (Advocate 1: keep `sys.executable`; Advocate 2: `sys.executable` plus a pytest check; Advocate 3: `sys.executable` plus a pytest check, exit codes 2-5 `blocked`) ⚠ decided for you — please review
- 2026-12-14 DEBATE Review R3-1/R3-2: the headless run's trace and the run's own log are ignored files that block every real run; trust them, or skip files the call created, or test in a fresh worktree? → trust only a direct-child `memory/event-trace/*.jsonl` and `.claude/verify-runs/*.log`; a fresh worktree is a writing git command (AC 3), a whole folder trusts moved files in `.created/` (hard rule) (Advocate 1: trust both folders, optionally narrowed to those files; Advocate 2: run the tests in a fresh detached worktree; Advocate 3: trust only the direct-child `.jsonl` and `.log` files) ⚠ decided for you — please review
- 2026-12-14 Q (Supervisor to owner, decision 13, past the Debate cap): keep `CLAUDE_AUTO_VERIFY_RUN=1` for the hook's test run? A (owner): "Keep it (Recommended)".
- 2026-12-14 DEBATE Review R3-5/R3-6/R3-7: close or keep the gaps where git calls a changed tree clean (`core.fileMode=false`, `core.trustctime=false`, an empty untracked folder, the excepted result file)? → close the first three: `blocked` under `core.fileMode=false`, `core.trustctime=false` or `core.checkStat=minimal` (read-only `git config --get`), and on an empty untracked folder (`ls-files --directory`); keep the result file as a written gap, because the hook writes its own row there (Advocate 1: hash every tracked file and list empty folders, keep the result file; Advocate 2: hash every tracked file, list empty folders, a grep guard for the result file; Advocate 3: read the three git settings, keep the folder and the result file) ⚠ decided for you — please review
- 2026-12-15 Q (Supervisor to owner, review round 4, past the Debate cap): R4-1 a `.pytest_cache/` already in a worktree; R4-2 folders the hook's move emptied. A (owner): "Trust it (Recommended)"; "Remove new empties (Recommended)".
- 2026-12-15 Q200 (owner): R6-1 fix — option 1, "the hook also runs the folders of test files that import a changed test module, found with read-only git grep"; fix the two P3s too.
- 2026-12-15 Q201 (owner): R7-2 — "Importer files only (Recommended)": the hook runs each importing test file, not its whole folder.
- 2026-12-15 Q205 (owner): T423 R9-1 — "Fix R9-1, write a gap (Recommended)": a found `__init__.py` runs its package folder; the import forms the word search cannot see are a written gap in AC 1 and `tracks.md`.
- 2026-12-15 Q206 (owner): T423 R10 — R10-1 "Fix: run it if it has tests (Recommended)"; R10-2/R10-3 "R10-2 blocked, R10-3 gap (Recommended)".
- 2026-12-15 Q207 (owner): T423 R11 — R11-1 "Run every found file (Recommended)"; R11-2 "Block any link (Recommended)".
- 2026-12-15 Q208 (owner): T423 verify run FAIL at `eb042583` — V-1 against R4-2: "Verify run wins (Recommended)": the before-call move of a stray `/verify` file removes the folders it emptied; R4-2 keeps every other folder from before the call. V-2: an empty task ID is a usage error.
