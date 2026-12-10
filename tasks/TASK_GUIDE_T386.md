# TASK_GUIDE — T386: Tests that read live state, or race the hook, fail now and then
**Date**: 2026-11-29
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P2
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt. Read `memory/MEMORY.md` in full only if your work reaches what the slice misses
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C2 process from the Complexity matrix in your role guide

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-27 [admin] from the T385 reviews, `tasks/TASK_REVIEW_T385.md`):
> Tests that read live state: `test_bugfix_evidence_parity.py` reads real parked reports (its sandbox does not replace `worktree_tasks_dirs()`, 5 fail while any ticket is parked); `test_auto_verify_skip_pass.py::test_ac3_one_path_outside_the_list_and_a_skip_answer_stays_blocked` fails now and then; the T385 working-directory guard misses wider-scope fixtures and `.claude/hooks/tests`

User, 2026-11-29, session `bc230ba9` (`[ticket]`):
> "Work ticket T386 [ticket] ... Do not touch .claude/hooks/ beyond its tests if the guide keeps the hooks out of scope; if a fix needs a hook change, say so."

Causes found before this guide (read from the code):
- Part 1: `GateSandbox` (`.claude/hooks/tests/test_bugfix_evidence_parity.py:96`) replaces `KANBAN`, `TASKS_DIR` and `TRACE_DIR`, but not `worktree_tasks_dirs()` (`.claude/hooks/pre_bash_block_unsafe_merge.py:434`), so `parked_blockers` reads the real `../wt-*/tasks/TASK_REVIEW_*.md` parked lines (T385 review, round 2 proof: `5 failed` as is, `5 passed` with it patched to `[]`).
- Part 2: `_row` (`tests/test_auto_verify.py:213-218`) asserts exactly one `verify` row. The hook's `write_row` (`.claude/hooks/stop_auto_verify.py:461`) opens the review file with `"w"` (truncate) before it writes, so a poll in that gap reads a file with no row and fails with `assert 0 == 1` / `len([])` — the error the T385 reviewer saw.
- Part 3: the T385 guard (`tests/conftest.py`) is function-scoped and covers only `tests/`. A module-scoped fixture, `setup_module`/`teardown_module` or `setUpClass` that changes directory is not caught, and `.claude/hooks/tests` has no guard (T385 review round 1, P2 3 and 4).

**Restated intent**:
> The suite gives the same result whatever tickets are parked and however the hook's writes are timed: the bugfix-parity tests read only their sandbox; the verify-row poll waits through a half-written file; and a test, fixture or module that leaves the working directory changed fails itself, in `tests/` and in `.claude/hooks/tests`.

**Out of scope**:
- Any hook code under `.claude/hooks/` other than its `tests/` folder. The truncate-then-write race in `write_row` is a real hook defect (any reader in the gap sees an empty file); its fix (write a temp file, then `os.replace`) is a hook change and goes to a follow-up ticket.
- A chdir at import time (T385 review case F): it needs a check after collection.

**Requirement Refs**: None — the repo has no `PRD.md`.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (the board row and the user's T386 request)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (N/A: no `PRD.md`)

---

## Dependencies & Reachability

**Depends on**: T385 (Done, merged at `43e3aa59`) — the function-scoped guard in `tests/conftest.py`

**Entry point**: `Standalone — N/A` (test infrastructure only: no runtime surface)

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | With a parked report in a worktree `tasks/` folder, `test_bugfix_evidence_parity.py` passes: its sandbox makes `worktree_tasks_dirs()` return only sandbox folders, and puts the original back after | "5 fail while any ticket is parked" |
| 2 | `_wait_row` keeps polling when the review file has no `verify` row yet (a half-written file) and returns the row once written; a file that never gets the row still fails at the deadline | "fails now and then" |
| 3 | A module-scoped fixture, `setup_module`, `teardown_module` or `setUpClass` that leaves the directory changed fails with the guard's message, and the directory is put back | "misses wider-scope fixtures" |
| 4 | The same guard runs for `.claude/hooks/tests` | "and `.claude/hooks/tests`" |
| 5 | A guard reads a deleted working directory as "changed" and restores it, instead of erroring on the next test | T385 review P2 4 ("blames the victim and restores nothing") |

---

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider tests/test_cwd_guard_t386.py tests/test_cwd_guard_t385.py .claude/hooks/tests/test_bugfix_evidence_parity.py .claude/hooks/tests/test_auto_verify_skip_pass.py tests/test_auto_verify.py
```

### Evidence

> Filled at Stage 4/5 in `tasks/TASK_REVIEW_T386.md`.

---

## Demonstration

BEFORE (main `4e98afaa`, any ticket parked): `test_bugfix_evidence_parity.py` → `5 failed`.

---

## Approach

**Pattern reference**: `GateSandbox.__init__`/`cleanup` (save and restore module attributes); `tests/conftest.py` (T385 guard).

**Vital slice**: one shared guard module with a function-scoped and a module-scoped autouse fixture, loaded by both `conftest.py` files; `GateSandbox` also swaps `worktree_tasks_dirs`; `_row` returns "no row yet" for the wait loop.

**Cut list**:
- the hook-side atomic write in `write_row` (follow-up ticket, hook change)
- import-time chdir detection (case F)

---

## Edge Case Checklist

- [ ] The directory is deleted by the test (`getcwd` raises): the guard restores and fails the offender
- [ ] A test that uses `monkeypatch.chdir` still passes
- [ ] The parity sandbox restores `worktree_tasks_dirs` after each test, also on failure
- [ ] Every new condition has a test that fails without it

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `tests/cwd_guard.py` | new: the shared guard fixtures |
| `tests/conftest.py` | load the shared guard |
| `.claude/hooks/tests/conftest.py` | load the shared guard |
| `.claude/hooks/tests/test_bugfix_evidence_parity.py` | `GateSandbox` swaps `worktree_tasks_dirs` |
| `tests/test_auto_verify.py` | `_row` / `_wait_row` wait through a file with no row |
| `tests/test_cwd_guard_t386.py` | new tests |
| `tests/test_cwd_guard_t385.py` | only if its probes need the shared module |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/*.py`, `.claude/hooks/lib/` | the user: hooks only through their tests |
| `.claude/settings*.json` | the user; it holds uncommitted work |

---

## Completion Checklist

- [ ] Implementation done
- [ ] `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` run
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T386.md`
- [ ] `memory/MEMORY.md` updated

---

## Questions Log
