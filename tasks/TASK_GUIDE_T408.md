# TASK_GUIDE — T408: Merge gate blocks a missing board file when `.claude/board.json` is unusable
**Date**: 2026-12-10
**Complexity Level**: C1
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (guard change: the owner approves the hook edit, board row)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process (brainstorm / decompose / verify depth) from the Complexity matrix in your role guide (`agents/common-infrastructure.md`)
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md` — C1 and one known hook file, so skip unless the work grows

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-30 as T406, renumbered T408 on 2026-12-01, from T404 / T162 review P2-2):
"Merge gate: with a broken `.claude/board.json` (board mode `unusable`) and no `PROJECT_KANBAN.md`, a merge or push still exits 0; an agent can corrupt `board.json` and move the board file for a silent pass (T404 Debate, decision 21, Advocate 2: `.claude/hooks/lib/board/moments.py:10` "each picks the side that cannot loosen a gate"; the sensitive-path hook already counts `unusable` as online, `.claude/hooks/pre_tool_sensitive_path.py:1123`). Decide: block on every mode but `local`, with a message that names `.claude/board.json`, against T162 AC 5 (a local project with no board still allows)."

Source record: `tasks/TASK_REVIEW_T404.md:29` (decision 21, "⚠ decided for you — please review"; Advocate 2's gap registered here, not dropped).

Code today (`.claude/hooks/pre_bash_block_unsafe_merge.py`, around line 3891-3910): `mode = board_mode(ROOT)`; on `FileNotFoundError` for `PROJECT_KANBAN.md` it blocks only `if mode == "online"`, then `sys.exit(0)`. So mode `unusable` with no board file allows every push and merge with no output.

**Restated intent**:
> When `.claude/board.json` exists but cannot be read (mode `unusable`) and `PROJECT_KANBAN.md` is missing, the merge gate blocks a push or merge, and its message names `.claude/board.json` so the user knows what to fix. Local mode (no `board.json`, or one that names no board) with no board file still allows, as T162 AC 5 requires.

**Out of scope** (what this task explicitly does NOT do):
- Any change to `board_mode()` in `.claude/hooks/lib/board/moments.py` or to what counts as `unusable`.
- Pulling the board in mode `unusable` (it still never pulls).
- The behaviour when `PROJECT_KANBAN.md` exists (mode `unusable` with a board file keeps today's evaluation).
- Other hooks that read `board_mode` (the sensitive-path hook already treats `unusable` as online).

**Requirement Refs**:
- T162 AC 4 and AC 5 (`tasks/TASK_GUIDE_T162.md:68-69`): AC 4 extended to `unusable`; AC 5 unchanged.
- NFR-005 (board mode safety side), via `moments.py:10`.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [ ] Restated intent confirmed to match the user's request (by Supervisor / user — not the implementing agent)
- [ ] Domain terms align with `PROJECT_SPEC.md` glossary (`grill-with-docs` run if terminology was fuzzy)
- [ ] Every Acceptance Criterion below traces to a line in the Requirement
- [ ] All Requirement Refs exist in `PRD.md` and are fully covered by the Acceptance Criteria above
- [x] Decision D1 below answered by the owner (the board row says "Decide") — owner, 2026-12-10: A

> An agent must NOT start implementing until this gate is checked. If anything here is unclear,
> STOP and ask the Supervisor (Karpathy: Think Before Coding).

### Decision for the owner (answered 2026-12-10)

**D1 — which modes block on a missing board file.**
- **A (recommended):** every mode but `local` (`online` and `unusable`). Follows `moments.py:10` and matches the sensitive-path hook. T162 AC 5 still holds, because AC 5 is about `local` only.
- **B:** keep `online` only (T404 decision 21 as debated) and close T408 with a written reason.

**D1 resolved = A** (owner, 2026-12-10; asked as Q70). A broken `.claude/board.json` (mode `unusable`) with no `PROJECT_KANBAN.md` blocks merge and push in every mode except `local`, with a message that names `.claude/board.json`.

---

## Dependencies & Reachability

**Depends on**: T404 (Done)
**Base**: T404 is merged; its decision 21 and the T162 tests in `tests/test_board_untrack_kanban.py` are the base.

**Entry point**: `pre_bash_block_unsafe_merge.py` (PreToolUse Bash hook; the `FileNotFoundError` branch after `mode = board_mode(ROOT)`)

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `.claude/board.json` holds invalid JSON, `PROJECT_KANBAN.md` is missing: `git push origin main` and `git merge fix/t900-x` each get `"decision": "block"` | "a merge or push still exits 0" |
| 2 | The block reason in AC 1 names `.claude/board.json` (that it cannot be read) | "with a message that names `.claude/board.json`" |
| 3 | Local mode (no `.claude/board.json`) with no `PROJECT_KANBAN.md`: the gate allows with empty stdout (existing `test_local_missing_board_still_allows` still passes) | T162 AC 5 |
| 4 | Online mode with no board file after a failed pull: still blocks with the `python3 scripts/board_sync.py pull` message (existing T162 tests unchanged and passing) | T162 AC 4 |
| 5 | Mode `unusable` with no `PROJECT_KANBAN.md`, command `git status`: no block | negative: only push and merge are gated |
| 6 | Mode `unusable` runs no pull (no `board_sync.py` subprocess) | Out of scope: no pull in `unusable` |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | `board.json` = `{not json`, no board file, `git push origin main` | stdout JSON `decision: block`, reason contains `.claude/board.json` | automated test |
| 2 | same, `git merge fix/t900-x` | same block | automated test |
| 3 | no `board.json`, no board file, push | exit 0, stdout `""` | existing automated test |
| 4 | `board.json` = `{not json`, no board file, `git status` | no block | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest tests/test_board_untrack_kanban.py .claude/hooks/tests/test_merge_gate_my_tasks.py tests/test_pull_moments.py -q
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T408.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T408.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/pre_tool_sensitive_path.py` `is_online()` (around line 1145): "an unusable board.json counts as online" — the same safe-side reading. Tests: imitate `tests/test_board_untrack_kanban.py` `make_project` / `gate` and the T162 tests at lines 213-247.
**Vital slice**: the one `FileNotFoundError` branch in `pre_bash_block_unsafe_merge.py`: `if mode != "local":` with a reason chosen by mode.
**Cut list**: none — the change is one condition and one message.

With D1 = A: change `if mode == "online":` to `if mode != "local":`. For `unusable`, the reason says `.claude/board.json` cannot be read and that `PROJECT_KANBAN.md` is missing; tell the user to fix or remove `.claude/board.json` (removing it is local mode). Keep the `online` message as is. Update the comment above the branch (T162 text) so it names the new mode (LR-0005: stale text).

---

## Edge Case Checklist

- [ ] `board.json` exists but is empty, or is a folder, or is unreadable (permissions): all are `unusable` per `board_mode`; one test for invalid JSON is enough, the others go through the same function
- [ ] `board.json` is valid JSON with no `board` key: that is `local`, so it still allows (AC 3 spirit)
- [ ] The test must fail on today's `main` (LR-0003: no test that cannot fail) — run it once before the fix
- [ ] `notes` from a pull are empty in `unusable` (no pull), so the reason holds only the new line
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for "Local and unusable configs never pull", "in board mode online", `T162` comments, `docs/claude-md/` board-mode text and `site/` lines that say a missing board blocks only online

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | the missing-board branch blocks in `unusable` too, with its own message; comment updated |
| `tests/test_board_untrack_kanban.py` | new tests for AC 1, 2, 4/5 (`unusable` push, merge, `git status`) |
| docs that state the old rule, if the stale-text grep finds any | one-line fix each |
| Pre-existing pin tests | Grep `.claude/hooks/tests/` and `tests/` for `is missing in board mode online` and for the branch's comment text; check `test_merge_gate_guard.py` (it pins parts of this hook), `test_agent_guide_dedup.py`, `test_vital_slice.py` and the memory budget tests. Repoint or escalate each one found. |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/lib/board/moments.py` | `board_mode` stays as is (out of scope) |
| `.claude/hooks/pre_tool_sensitive_path.py` | already safe; other tickets (T409) own it |
| `.claude/settings.json` | no hook wiring change |

---

## Test Plan

Red first: add the `unusable` tests to `tests/test_board_untrack_kanban.py` and see AC 1 fail on the branch before the fix. Then the one-condition fix; then the Verification Command; then the full suite (compare failures to `main`, which today has 2 known failures).

---

## Completion Checklist

- [ ] Owner answered D1; owner approved the hook edit (guard change)
- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Risk High)
- [ ] Lint passes
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T408.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] Auto verify run (`python3 .claude/hooks/stop_auto_verify.py --start T408`) passed
- [ ] `memory/MEMORY.md` updated (if new patterns or feedback learned)
- [ ] Supervisor notified: task ready for Stage 4 review
