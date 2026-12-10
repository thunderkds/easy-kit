# TASK_GUIDE — T402: The auto verify hook writes the review file in place, so a reader can see no `verify` row
**Date**: 2026-11-30
**Complexity Level**: C1
**Risk Level**: Medium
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
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md` — skip: C1, one file

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-29 [ticket] from T386, its guide's cut list): "The auto verify hook's `write_row` (`.claude/hooks/stop_auto_verify.py:461`) opens the review file with `"w"` before it writes, so any reader in that gap (a test poll, the merge gate, a session) sees a file with no `verify` row; write a temp file, then `os.replace`."

**Restated intent**:
> Every reader of a review file or `tasks/MINIMAL_LOG.md` sees either the whole old text or the whole new text, never an empty or half-written file, while the auto verify hook writes its result.

**Out of scope**:
- A lock between the hook and a live session editing the same file (a lost update stays possible; the hook already re-reads before it writes).
- `write_slot` and other writers outside `stop_auto_verify.py`.
- Any change to the row format, the Notes words or the merge gate.

**Requirement Refs**: none in `PRD.md` (a defect in T188's auto verify hook).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor, 2026-11-30: matches the board row)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (auto verify, review file, Decision record)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No `PRD.md` refs apply

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `write_row`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `write_row` writes the new text to a temp file in the same folder, then `os.replace`s it over the review file; the review file is never opened with `"w"` | "write a temp file, then `os.replace`" |
| 2 | `write_verify_line` (same file, line ~489, same `"w"` pattern on `tasks/MINIMAL_LOG.md`) does the same | "any reader in that gap" — the minimal track reads the Decision record the same way |
| 3 | A reader that polls the file during many writes never reads a text without a `verify` row (or `verify:` line) | "sees a file with no `verify` row" |
| 4 | A symlink at the review path is replaced, not written through (the `session_start_resume_mark.py:42` rule); a failed write leaves the old file and no temp file behind | negative / boundary |
| 5 | The text written is byte-identical to what the in-place write gave (existing auto verify tests pass unchanged) | no behaviour change |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | a review file with an unticked `verify` row; `write_row` called | the file has the new row; `os.replace` was called once with a temp path in the same folder | automated test (monkeypatched `os.replace`) |
| 2 | a reader thread reads the file in a loop while `write_row` runs 200 times | every read has a `verify` row | automated test |
| 3 | `f.write` raises inside the temp write | the old file is unchanged; no `*.tmp` file is left | automated test |
| 4 | the same three for `write_verify_line` on a `MINIMAL_LOG.md` | same results | automated test |

### Verification Command (exact, runnable)

```bash
python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_t402_atomic_verify_write.py .claude/hooks/tests/ -k "auto_verify or t402" -q -p no:cacheprovider
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T402.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T402.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/lib/auto_closeout.py:200` `_write` — `tmp = f"{path}.{os.getpid()}.tmp"`, write, `os.replace(tmp, path)`. Reuse that shape (or import it, if the import adds no cycle).

**Vital slice**: the two `"w"` opens in `stop_auto_verify.py` become one temp-and-replace helper.
**Cut list**: a lock against a live session's edit (a lost update, not a torn read: out of scope); `write_slot`; `fsync` (a crash mid-write is not this defect).

Write one small helper in `stop_auto_verify.py` (or reuse `auto_closeout._write`), call it from `write_row` and `write_verify_line`, remove the temp file in a `finally` when `os.replace` did not run.

---

## Edge Case Checklist

- [ ] The temp file is in the same folder (`os.replace` across file systems fails)
- [ ] The file's mode is not widened by the new file (review files are `0644`; check `umask`)
- [ ] A symlink at the path is replaced, not followed
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for `opens the review file with "w"` and T386's cut-list note

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/stop_auto_verify.py` | `write_row`, `write_verify_line`: temp file + `os.replace` |
| `.claude/hooks/tests/test_t402_atomic_verify_write.py` | new tests for AC 1-4 |
| Pre-existing pin tests | grep `.claude/hooks/tests/` for `stop_auto_verify.py` size or line pins and for `open(review_path, "w"`; T386's race tests (`test_*live_state*`) may now pass without their retry — keep them |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json` | the owner's (user 2026-11-30) |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | the merge gate is not part of this fix |

---

## Test Plan

Unit tests with a temp review file: monkeypatch `os.replace` to record its call; a reader thread for the torn-read check; a raising writer for the failure path. Then the auto verify test files.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Medium risk)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T402.md` (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run
- [ ] Supervisor notified: task ready for Stage 4 review
