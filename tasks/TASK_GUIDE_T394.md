# TASK_GUIDE — T394: `board_view.py` cases left open by the T362 review
**Date**: 2026-11-29
**Complexity Level**: C1
**Risk Level**: Low
**Priority**: P3
**Assigned agent**: common-infrastructure
**Agent guide**: `agents/common-infrastructure.md`
**Branch**: `fix/t394-board-view-cases`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read this file, then `tasks/TASK_REVIEW_T362.md` § Stage 4 code review, round 2
3. Read `agents/common-infrastructure.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (2026-11-29, from the T362 review round 2): "with an odd number of backticks in a row, a `|`
inside a closed code span splits the field, and the test for that fallback passes with the fallback
removed; also open from the T362 review: two row shapes are dropped with no warning, `**` globs joined by
`,` lose their stars, a bold-heavy field renders slowly, small Blocked-table and error-message cases".

**Out of scope**: R2-P3-3 (watch note wording), P3-9 (card height at 1280x800), any CSS or layout change.

### Requirement Fidelity Gate

- [x] Restated intent confirmed (auto (Supervisor); the board row quoted)
- [x] Every Acceptance Criterion traces to a finding of the T362 review

---

## Dependencies & Reachability

**Depends on**: T362
**Entry point**: `scripts/board_view.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to |
|---|----------------------|-----------|
| 1 | A `\|` inside a closed code span does not split a field when a span ends in a backslash, or when the stray backtick elsewhere stands alone between spaces or is the apostrophe of `n't`. Any other stray backtick splits as before this task | R2-P2-1 |
| 2 | The stray-backtick test fails when the fields are not split | R2-P2-2 |
| 3 | A `*` bullet row and a row with an unbolded task or tracker ID before a dash, a `\|` or the end of the line are shown; a plain checklist line, such as `UTF-8 handling`, is not a task | P3-1 |
| 4 | `**.py,**.js` globs keep their stars; bold marks around text are still dropped | P3-3 |
| 5 | A field with 20,000 bold openers renders in under 5 seconds | R2-P3-1 |
| 6 | In the Blocked table a linked ID shows as the ID, a `—` or `-` row is not a task, and a second table's header is not a task | R2-P3-2 |
| 7 | In watch mode a failed write names the output page, never a temp file; a blank `Last updated` shows no note | P3-5, P3-8 |
| 8 | The current `PROJECT_KANBAN.md` renders the same cards as before | no regression |

---

## Evaluation & Acceptance

### Success Criteria

The tests in `tests/test_t394_board_view_cases.py` and `tests/test_t362_board_view.py` pass; they failed
before the change.

### Verification Command

```bash
python3 -m pytest -q -p no:cacheprovider tests/test_t394_board_view_cases.py tests/test_t362_board_view.py
```

### Evidence

> Filled in `tasks/TASK_REVIEW_T394.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T394.md`.

---

## UI / Design Acceptance Criteria

No CSS, markup structure or layout changes: only which text lands in which card. The three design rows are
N/A with that reason, provided AC 8 holds (same cards for the real board).

---

## Approach

Set a stray backtick aside (alone between spaces, or between two letters) before reading code spans; keep
the split-everything fallback for text that stays unclear. Narrow the bold pattern so a pair holds no
further `**`.

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/board_view.py` | the fixes |
| `tests/test_t394_board_view_cases.py` | new |
| `tests/test_t362_board_view.py` | two assertions: chip markup (AC 2), linked Blocked ID (AC 6) |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `site/**`, `MANIFEST` | nothing user-facing is added |
