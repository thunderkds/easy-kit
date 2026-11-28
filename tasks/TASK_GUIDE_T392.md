# TASK_GUIDE — T392: `agent-ws run` keeps its own build folder under `GIT_DIR`, and says when old Python skips a `target-dir`
**Date**: 2026-11-29
**Complexity Level**: C1
**Risk Level**: Medium
**Priority**: P2
**Assigned agent**: common-infrastructure
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`, this file, `agents/common-infrastructure.md`
2. Read `docs/agent-ws.md` and `scripts/agent_ws.py` (`Repo`, `lease_for_cwd`, `named_target`)

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, T392: "agent-ws `run`: with `GIT_DIR` naming another repository it passes the caller's
`CARGO_TARGET_DIR` through, so two worktrees can share one build folder (seen in the T384 verify run,
also on the older script; cause not traced); and on Python before 3.11 a project's own `target-dir`
is ignored with no message".

**Restated intent**:
> A `run` from a task worktree always builds into that worktree's own folder, whatever git variables
> the caller exported. When Python is too old to read the project's `target-dir`, the user is told.

**Out of scope**:
- Reading TOML on Python before 3.11
- `scripts/cleanup_task.py`
- The environment the command behind `run --` receives, apart from `CARGO_TARGET_DIR`

**Requirement Refs**: none — a defect task from the board.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (auto (Supervisor))
- [x] Domain terms align with the glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No Requirement Refs to check

---

## Dependencies & Reachability

**Depends on**: T384

**Entry point**: `def lease_for_cwd` in `scripts/agent_ws.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `run` from a worktree, with `GIT_DIR` naming another repository and the caller's `CARGO_TARGET_DIR` set, gives the command the worktree's own build folder | "passes the caller's `CARGO_TARGET_DIR` through" |
| 2 | The command behind `run --` still receives the caller's `GIT_DIR` unchanged | out of scope line 3 |
| 3 | `run` without those variables behaves as before | same |
| 4 | Without `tomllib`, when a cargo config between the call's folder and the worktree root names `target-dir`, `run` prints one line on stderr that says the folder was not read and why, and still builds into the worktree's own folder | "ignored with no message" |
| 5 | Without `tomllib` and with no `target-dir` in any such config, nothing is printed | same |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | `GIT_DIR` of a second repository exported | the worktree's folder, not the caller's | automated test, red before the change |
| 2 | `tomllib` unavailable, `target-dir` named | one stderr line | automated test, red before the change |
| 3 | `tomllib` unavailable, no `target-dir` | no stderr line | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest .claude/hooks/tests/test_agent_ws_t345.py .claude/hooks/tests/test_agent_ws_t379.py .claude/hooks/tests/test_agent_ws_t384.py .claude/hooks/tests/test_agent_ws_t392.py -q
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T392.md`.

---

## Approach

**Pattern reference**: `scripts/agent_ws.py` `why_not_used`, which already asks git with the `GIT_*`
variables removed.

**Vital slice**: the repository lookup, and one message.
**Cut list**: a TOML fallback parser; the same variables in `cleanup_task.py`.

---

## Edge Case Checklist

- [ ] `GIT_WORK_TREE` and `GIT_COMMON_DIR` have the same effect as `GIT_DIR`
- [ ] `new`, `rm` and `gc` use the same lookup
- [ ] A cargo config that cannot be read prints nothing new
- [ ] Pin-test pre-flight: grep the tests for pins on `scripts/agent_ws.py` line counts or text

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/agent_ws.py` | the repository lookup ignores git's location variables; one message without `tomllib` |
| `.claude/hooks/tests/test_agent_ws_t392.py` | new tests |
| `docs/agent-ws.md` | one line for each behaviour |
| Pre-existing pin tests | grep `tests/` and `.claude/hooks/tests/` for `agent_ws.py` pins |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `scripts/cleanup_task.py` | out of scope |

---

## Test Plan

Write each test first and see it fail, then change the script. Run the four agent-ws test files.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Medium risk)
- [ ] Tests written AND pass
- [ ] `Skill({ skill: "verify" })` run

## Questions Log

- 2026-11-29 DEBATE where to drop git location variables → filtered environment in `git()` plus removal in `main()` (Advocate 1: remove once in `main()`, restore for the `run` child; Advocate 2: filtered environment in `git()` plus removal in `main()`) ⚠ decided for you — please review
