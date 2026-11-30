# TASK_GUIDE — T403: A test-only task can pass auto verify on its own
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P2
**Assigned agent**: common-infrastructure (the owner writes the code: `.claude/hooks/` changes are the owner's, user 2026-11-30 [ticket])
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/common-infrastructure.md`
6. Read `memory/codebase-map.md` (C2)

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-29 [ticket] from T386): "A test-only task can never pass auto verify on its own: the run answers SKIP (no runtime surface), but the hook takes a SKIP only for a docs-only diff, and that list (`.claude/hooks/lib/verify_record.py:75-87`, `docs/claude-md/tracks.md:497-498`) leaves out `conftest.py`, `.sh` files, `tests/lib/`, `merge_gate_guard.py` and test helpers not named `test_*.py` (e.g. `tests/cwd_guard.py`); decide a path for such tasks without letting a `conftest.py` change (it runs in every test) pass unseen." Needs the owner's choice of rule before start.

**Restated intent**:
> A task that changes only test files reaches a `verify` pass or fail from the hook, and a change to a file that runs in every test (`conftest.py`) is run and judged, never passed on a SKIP.

**Rule choice — OPEN, put to the user 2026-11-30; do not start until one is recorded here:**

- **A (Supervisor's recommendation): run the changed tests.** A test-only diff is its own class. On a SKIP the hook does not pass it; it asks `/verify` to run the changed test files and suites (the T368 shell-suite path, widened to `conftest.py`, `tests/lib/`, helpers) and takes PASS or FAIL from their exit code. Nothing passes unseen.
- **B: widen the docs-only list.** Add test helpers and `tests/lib/` to the SKIP-pass list; keep `conftest.py`, `merge_gate_guard.py` and `.sh` out. Those still block and go to the user's `/verify`.
- **C: keep the rule, write it down.** A test-only task stays `blocked` and always goes to the user's `/verify`; `docs/claude-md/tracks.md` says so.

**Chosen rule**: A — run the changed tests (user, 2026-11-30 [ticket]: "A: run the tests (Recommended)")

**Out of scope**: the docs-only rules for `tasks/`, `memory/`, `docs/` and root `*.md`.

**Requirement Refs**: T289 (no runtime surface), T368 (shell suite request).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Rule chosen by the user and written above (A, 2026-11-30)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (auto verify, docs-only, SKIP)
- [x] Acceptance Criteria below fit the chosen rule (written for A)
- [x] Requirement Refs exist

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `docs_only_path`

---

## Acceptance Criteria (rule A)

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | A diff of only test files (any file under `tests/` or `.claude/hooks/tests/`, `conftest.py` included) is "test-only" | "a path for such tasks" |
| 2 | On a test-only diff the `/verify` request names each changed test file, suite and `conftest.py`, and asks for PASS or FAIL by exit code | "without letting a `conftest.py` change pass unseen" |
| 3 | A SKIP on a test-only diff is still `blocked` (never a pass) | "pass unseen" |
| 4 | A diff with one non-test file is not test-only | negative |
| 5 | `docs/claude-md/tracks.md` T289 text names the new class | doctrine matches the hook |

---

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_auto_verify_skip_pass.py .claude/hooks/tests/test_t403_test_only_verify.py -q -p no:cacheprovider
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T403.md`.

---

## Approach

**Pattern reference**: T368's `SHELL_SUITE` request path in `.claude/hooks/stop_auto_verify.py` and `.claude/hooks/lib/verify_record.py:87`.

**Vital slice**: the chosen rule for `conftest.py` and helpers.
**Cut list**: decided with the rule.

---

## Edge Case Checklist

- [ ] A renamed or deleted test file (renames are off in the diff)
- [ ] A symlink or gitlink under `tests/` is never test-only
- [ ] Pin-test pre-flight: `test_auto_verify_skip_pass.py` pins the docs-only list
- [ ] Stale references: `docs/claude-md/tracks.md:497-498`, the `verify_record.py` header comment

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/lib/verify_record.py` | the test-only class |
| `.claude/hooks/stop_auto_verify.py` | the `/verify` request |
| `docs/claude-md/tracks.md` | T289 text |
| `.claude/hooks/tests/test_t403_test_only_verify.py` | new tests |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json` | the owner's |

---

## Completion Checklist

- [x] Rule chosen and recorded
- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (High risk)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T403.md` (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run
