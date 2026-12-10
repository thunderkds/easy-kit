# TASK_GUIDE — T411: `board_sync.py push status` moves the row in local board mode, fails loudly, and knows `closed`
**Date**: 2026-12-08
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor implements; Gate 1)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process (brainstorm / decompose / verify depth) from the Complexity matrix in your role guide
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md` for directory layout, entry points, and blast-radius hotspots

---

## Requirement (Pillar 1 — Adapt the requirement)

Request from the owner's brain, 2026-12-08 (owner delegated decisions today), bug found by easy-personal-mcp T174:
"scripts/board_sync.py 'push status' does nothing in local board mode (PROJECT_KANBAN.md) but still exits 0, and there is no 'closed' state. Wanted: in local mode it moves the ticket row to the target column (Todo / In Progress / Ready for Review / Done / Closed), fails with a clear message and non-zero exit on unknown IDs or states, and supports a closed state; tests first."

Confirmed on `main` at `169f1fca`:
- `scripts/board_sync.py:` `main()` returns 0 with `board mode is local ...; nothing to push` (stderr) before `push()` runs, for every `push` in local mode. The state check (`STATUS_SECTIONS`) and the ID check (`task_id_pattern`) never run there, so `push status T1 bogus` also exits 0.
- `STATUS_SECTIONS` holds `todo`, `in-progress`, `ready-for-review`, `done` only. `render.SECTIONS` already has `Closed` (heading `### Closed (will not do)`, checkbox `~`).
- `tests/test_board_push.py::test_local_mode_does_nothing` pins today's behaviour for `("push", "status", "T1", "done")` (exit 0, nothing written).

**Restated intent**:
> In local board mode, `board_sync.py push status <ID> <state>` really moves the ticket's row in `PROJECT_KANBAN.md` to the section for `<state>`, and every failure (unknown ID, unknown state, no board file, ambiguous row) prints a clear `[board]` message and exits non-zero. `closed` is a valid state in both board modes.

**Out of scope**:
- `push comment`, `flush`, `status`, `decide` in local mode: unchanged (they stay a no-op with exit 0).
- Writing notes or dates into the moved row (the caller edits the row text; this only moves it).
- Fixing the duplicate T406 row under `### Ready for Review` on today's board (see edge case: the command refuses it).
- Any change to `.claude/settings.json` or `.claude/hooks/*.py` hook entry files.

**Requirement Refs**: no `PRD.md` FR for local `push status`; traces to T156 (`push`) and the request above.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, 2026-12-08; owner delegated decisions to the brain)
- [x] Domain terms align with `PROJECT_SPEC.md` (board mode `local` / `online`, board cache, section)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] Requirement Refs: none in `PRD.md`; the request is the reference

---

## Dependencies & Reachability

**Depends on**: None

**Entry point**: `python3 scripts/board_sync.py push status <ID> <state>`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | Local mode: `push status <ID> <state>` for `todo`, `in-progress`, `ready-for-review`, `done`, `closed` moves the row (and only it) to the top of `### Todo` / `### In Progress` / `### Ready for Review` / `### Done` / `### Closed (will not do)`; exit 0; prints `[board] moved <ID> to <Section>` | "moves the ticket row to the target column" |
| 2 | The moved row's checkbox follows `render.CHECKBOX`: `[x]` in Done, `[~]` in Closed, `[ ]` elsewhere; the rest of the row text is byte-identical; every other line of the file is unchanged | "moves the ticket row" |
| 3 | Unknown state (e.g. `bogus`) → non-zero exit, stderr names the allowed states; file unchanged. Holds in local and online mode | "fails ... on unknown states" |
| 4 | Unknown ID (bad pattern, or no row with `**<ID>**` in any section) → non-zero exit, stderr `[board] no row for <ID> in PROJECT_KANBAN.md` (or `is not a task ID`); file unchanged | "fails ... on unknown IDs" |
| 5 | `closed` is accepted in online mode too: it maps to the board's `Closed` name via `status_map`, else the default `Canceled`; `git_auto_status` does not own it | "supports a closed state" |
| 6 | A row already in the target section → exit 0, file unchanged, `[board] <ID> is already in <Section>` | boundary |
| 7 | No `PROJECT_KANBAN.md`, a missing target heading, or the ID found in 2+ rows → non-zero exit, clear message, file unchanged | "fails with a clear message" |
| 8 | Gate 5 is not bypassed: local `done` refuses (non-zero, names the gaps) unless the task's evidence passes the same check auto close-out uses (`auto_closeout.evidence_gaps` / `record_gaps`) | Hard-Stop Gate 5 (Supervisor decision, see Approach) |

---

## Evaluation & Acceptance

**Locked oracle**: tests/test_t411_board_push_local.py

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | tmp project, no `.claude/board.json`, kanban with T1 in Todo; `push status T1 in-progress` | exit 0; T1 row first under `### In Progress`; gone from Todo | automated test |
| 2 | same; `push status T1 closed` | row under `### Closed (will not do)` with `[~]` | automated test |
| 3 | `push status T1 bogus` | exit 2; stderr lists `todo, in-progress, ready-for-review, done, closed`; file bytes unchanged | automated test |
| 4 | `push status T999 todo` (no row) | exit non-zero; stderr names T999; file unchanged | automated test |
| 5 | T1 twice on the board | exit non-zero; file unchanged | automated test |
| 6 | `push status T1 done`, no review evidence | exit non-zero; names the gaps; file unchanged | automated test |
| 7 | online FakeBoard, `push status T1 closed` | status set to `Canceled` (or the `status_map` name) | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py -q
python3 -m pytest tests/ .claude/hooks/tests/ -q
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T411.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T411.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/lib/auto_closeout.py` — `_section_span`, `move_to_done`, `_lock`, `_write` (atomic replace under a lock); `scripts/board_sync.py::push` for argument checks and `[board]` messages.

**Vital slice**: local-mode row move for the five states with the AC 3/4/7 refusals, plus the `closed` slug.
**Cut list**:
- No row-text edits (dates, notes): callers keep doing that.
- No new CLI flag to force `done` past the evidence check; the owner moves such rows by hand as today.

Decisions (Supervisor, owner-delegated, 2026-12-08):
1. **Risk High**: the command writes `PROJECT_KANBAN.md`, which the merge gate, `wake` and auto close-out read; a wrong move or a free `done` changes what the gates allow.
2. **Order of checks moves before the local-mode return**: validate the state and the ID first in `main()`/`push()`, then branch on board mode. Today's early `return 0` stays only for `push comment`, `flush`, `status`, `decide`.
3. **`done` keeps Gate 5** (AC 8): reuse auto close-out's evidence check rather than invent one. If reuse needs more than a thin call, stop and ask the brain before widening scope.
4. **Online `closed`**: add `"closed": "Closed"` to `STATUS_SECTIONS` and `"Closed": "Canceled"` to `DEFAULT_BOARD_NAMES`.
5. **Target position**: top of the target section (same as `move_to_done`). `in-progress` targets `### In Progress`, never `### In Progress (blocked)`; a row found in `### In Progress (blocked)` may be moved out.
6. **Local `done` checks `evidence_gaps` only, not `record_gaps`** (brain, 2026-12-09, after Stage 4 round 2 finding P2-1): a CLI call has no verify run head or session, and the merge gate still demands the hook-written verify. AC 8's `/ record_gaps` is read as this.

---

## Edge Case Checklist

- [ ] Row found under `### In Progress (blocked)` or `## Blocked` table lines: only `- [.] **<ID>**` list rows count, never table rows or prose mentions
- [ ] `**T41**` must not match `**T411**` (exact `**<ID>**` token)
- [ ] ID normalised with `normalize_task_id` (lower-case `t1` works)
- [ ] Target heading `### Closed (will not do)` found by `render.HEADINGS`, not a hard-coded string
- [ ] Atomic write (temp file + `os.replace`) under the same lock as auto close-out; a failure leaves the file unchanged
- [ ] CRLF / no trailing newline at end of file: rest of the file byte-identical
- [ ] Docstring line `push status <ID> {todo,...}` and the `Board mode local ... does nothing` line updated
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for `push status` and `nothing to push` in `docs/`, `skills/`, `README*`, `site/`

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `tests/test_t411_board_push_local.py` | New oracle (written first, red) |
| `scripts/board_sync.py` | `closed` slug; validation before the local-mode return; local row move |
| `tests/test_board_push.py` | Narrow `test_local_mode_does_nothing`: drop the `push status` case (now covered by T411's oracle) |
| `.claude/hooks/lib/auto_closeout.py` | Only if a section helper must be shared (no behaviour change) |
| Pre-existing pin tests | `tests/test_board_push.py::test_local_mode_does_nothing` (narrow, above). Grep `tests/` and `.claude/hooks/tests/` for `STATUS_SECTIONS`, `nothing to push`, `ready-for-review` before starting; also `test_agent_guide_dedup.py`, `test_vital_slice.py`, memory budget tests |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json`, `.claude/hooks/*.py` entry hooks | Owner's order: never change .claude settings or hooks |
| `PROJECT_KANBAN.md` content outside the T411 row | Tests use tmp boards only |

---

## Test Plan

Tests first in `tests/test_t411_board_push_local.py` (tmp project, `sync.main([...], root=tmp)` like `tests/test_board_push.py`), covering Success Criteria 1–7; watch them fail on `main`; then the smallest change; then the full suite (`python3 -m pytest tests/ .claude/hooks/tests/ -q`), compared with the `main` baseline.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Reviewer: T411 (fresh context) ran `code-review`
- [ ] `security-review` run (Risk High)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T411.md` (Hard-Stop Gate 5)
- [ ] Auto verify run (`python3 .claude/hooks/stop_auto_verify.py --start T411`) passed
- [ ] `memory/MEMORY.md` updated (if new patterns)
- [ ] Board row moved
