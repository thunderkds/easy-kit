# TASK_GUIDE — T362: Local-mode live board view

**Date**: 2026-11-29
**Complexity Level**: C2
**Risk Level**: Low
**Priority**: P3
**Assigned agent**: frontend-developer (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/frontend.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`.
2. Read the memory slice in your spawn prompt.
3. Read this file completely.
4. Read `agents/frontend.md`.

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, GitHub #99: "Local-mode live board view: a read-only HTML page rendered from
`PROJECT_KANBAN.md` (online mode already has Linear, T154)". Registered 2026-11-25, user: "if you can fix
all in this session, let do it in this session only [admin], if not, let note the new task".

**Restated intent**:
> In board mode `local`, a user runs one command and sees the board as a web page. The page follows
> later edits of `PROJECT_KANBAN.md` and never writes to the board.

**Out of scope**:
- Editing the board from the page (no drag and drop, no form).
- A web server or any network port.
- Online board mode features (Linear already shows the board).

**Requirement Refs**: none in `PRD.md` (board row request).

### Requirement Fidelity Gate

- [x] Restated intent confirmed to match the user's request — `auto (Supervisor)`
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (board, task, section)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (none)

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `scripts/board_view.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `python3 scripts/board_view.py` run in a project root writes one self-contained HTML file (default `reports/board.html`, `--out` changes it) and prints its path | "a ... HTML page rendered from `PROJECT_KANBAN.md`" |
| 2 | Each board section with its task rows shows in board order: heading, row count, and per task its ID, title, Risk, Priority and Complexity when the row has them; the rest of the row is reachable behind a closed "details" control | "rendered from `PROJECT_KANBAN.md`" |
| 3 | Done and Closed show a count and are folded; open work (Todo, In Progress, Ready for Review, Blocked) is open | "board view" |
| 4 | `--watch` rewrites the page when `PROJECT_KANBAN.md` changes, and the page reloads itself, until the user stops the command | "live" |
| 5 | Read-only: the command writes only the output file; it refuses an `--out` that is the board file itself | "read-only" |
| 6 | Board text is untrusted: every row text is HTML-escaped, the page has no script, and its Content-Security-Policy allows no network load | "read-only HTML page" |
| 7 | A missing board file gives one plain error line and exit code 2, no traceback, no output file | negative case |
| 8 | `scripts/board_view.py` is listed in `MANIFEST`, and `site/docs.html` says how to run it | kit installs get the command |

---

## Evaluation & Acceptance

### Success Criteria

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | a fixture board with all sections | the page holds each task once, in order | automated test |
| 2 | a title with `<script>` and a backtick span with `|` | escaped text; one card; no `<script` element | automated test |
| 3 | no board file | exit 2, one error line, no file | automated test |
| 4 | `--watch`, then an edit of the board | the page holds the new row | automated test |
| 5 | this repo's own board at 375px and 1280px | no sideways scroll, readable cards | screenshots |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider tests/test_t362_board_view.py
```

### Evidence

> **Moved.** See `tasks/TASK_REVIEW_T362.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T362.md`.

---

## UI / Design Acceptance Criteria

### 1. Visual Regression

| Screen / Component | Verification method | Expected result |
|-------------------|---------------------|-----------------|
| Board page | LLM vision on screenshots at 375px and 1280px | matches this guide (new page, no earlier baseline) |

### 2. Design-System Compliance

| Criterion | Verification method | Expected result |
|-----------|---------------------|-----------------|
| Colors match the kit report theme | token check against `templates/report_template.html` `:root` | same values for `--bg`, `--surface`, `--text`, `--cyan`, `--green`, `--amber`, `--red` |
| Typography matches the report theme | computed style / visual | `'Segoe UI', system-ui, sans-serif`, body at least 16px |
| Spacing | visual | cards on one grid, one corner radius |

### 3. Layout / Responsiveness

| Viewport | Verification method | Expected result |
|----------|---------------------|-----------------|
| Mobile (375px) | headless Chrome screenshot | one column, no sideways scroll |
| Tablet (768px) | headless Chrome screenshot | no sideways scroll |
| Desktop (1280px) | headless Chrome screenshot | sections readable, no sideways scroll |

### 4. UX Acceptance Criteria

| User story | User goal | Flow / state | Pass condition (observable) |
|------------|-----------|--------------|-----------------------------|
| "a read-only HTML page rendered from `PROJECT_KANBAN.md`" | see what is open now | default, this repo's board | the section counts and the In Progress cards show in the first screen at 1280px; the counts show in the first screen at 375px |
| same | see an empty board | a board with no rows | each section says "No tasks" |

---

## Approach

**Pattern reference**: `templates/report_template.html` (theme tokens) and `.claude/hooks/lib/board/moments.py` `row_fields` (split a row on unescaped `|`).

**Vital slice**: render the sections and cards from the board file, plus `--watch`.
**Cut list**:
- search and filter (the browser's find works on the page)
- a local web server
- per-task guide pages

`--watch` polls the file's modification time and writes the page again; the page carries a refresh
meta tag in watch mode only. This works from a `file://` URL with no port and no script.

---

## Edge Case Checklist

- [ ] `|` inside a backtick span or escaped as `\|` does not split a field
- [ ] the Blocked section may hold task rows or a table
- [ ] Stage Tracker is not shown as tasks
- [ ] a row with no Risk or Priority still shows
- [ ] watch mode survives a board file that is missing for a moment (an editor's save)
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep README and `site/` for a claim that local mode has no board view

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/board_view.py` | new command |
| `tests/test_t362_board_view.py` | new tests |
| `MANIFEST` | list the script |
| `site/docs.html` | one short entry on how to run it |
| Pre-existing pin tests | `tests/test_site_story.py`, `tests/test_site_visual_first.py`, `tests/test_site_content.py` pin site text; add text, never edit pinned text. Manifest tests: add a line only |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `PROJECT_KANBAN.md` format | hooks parse it |
| `.claude/hooks/**` | no hook change needed |

---

## Test Plan

Unit tests on a fixture board in a temporary folder, a watch test with a real subprocess, then a real run
on this repo's board with screenshots at 375, 768 and 1280.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review and fresh-context `Reviewer: T362`
- [ ] Tests written AND pass, output in the review file
- [ ] UI rows filled
- [ ] Auto verify run
