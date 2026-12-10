# TASK_GUIDE — T385: A full test run on `main` fails the same tests as a run by file
**Date**: 2026-11-27
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P1
**Assigned agent**: common-infrastructure
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt
3. Read this file completely
4. Read `agents/common-infrastructure.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, registered 2026-11-27 [admin] from the T379 run: "About 97 tests fail on unchanged `main` in a full suite run: most with `The current directory no longer exists` after some earlier test; 8 also fail alone". User: "let continuous to finish all tasks [admin]".

**Restated intent**:
> A full run of `tests/` and `.claude/hooks/tests/` fails no test only because an earlier test broke the shared process state. The tests that also fail alone are named, with their cause.

**Out of scope**:
- Raising any budget or moving a baseline to make a test pass
- Compacting `memory/MEMORY.md` (a human-run pass)
- Editing `site/`, the merge gate or `merge_gate_guard.py` (the unmerged T379 branch edits them)

**Requirement Refs**: None.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request — auto (Supervisor), `[admin]`
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] Requirement Refs: N/A

---

## Dependencies & Reachability

**Depends on**: None

**Entry point**: `Standalone — N/A: test code only`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | The test that breaks the process state for later tests is named, with evidence | "after some earlier test" |
| 2 | It leaves the state as it found it, and a new test fails if it does not | "broke the shared process state" |
| 3 | A full run fails only tests that also fail when run by file | restated intent |
| 4 | Each test that still fails alone is listed with its cause and what it waits for | "8 also fail alone" |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | A full run on the branch | failed IDs are a subset of the by-file failures | real run |
| 2 | The old test code | the new test fails | automated test |

### Verification Command (exact, runnable)

```bash
# ci: skip — the proof is a full-suite run of about 13 minutes; the new test file is named in the review
python3 -m pytest .claude/hooks/tests tests -q
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T385.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/tests/conftest.py` — suite-wide state is set and restored there.
**Vital slice**: find and fix the one polluter.
**Cut list**: the 8 by-file failures that need a memory compaction, a `site/` edit or the gate allowlist pin.

---

## Edge Case Checklist

- [ ] More than one polluter
- [ ] Pin-test pre-flight: filled below before work starts
- [ ] Stale references: grep for old wording of any fact changed

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| the polluting test file, or `.claude/hooks/tests/conftest.py` | restore the state |
| one new test file | AC 2 |
| Pre-existing pin tests | none known before the polluter is named |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | T319 holds it |
| `site/`, `.claude/hooks/pre_bash_block_unsafe_merge.py`, `merge_gate_guard.py` | T379 holds them |

---

## Test Plan

Probe each test for a changed or deleted working directory, fix, then a full run compared with a by-file run by failure ID.
