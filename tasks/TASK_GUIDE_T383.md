# TASK_GUIDE — T383: A board set up for the Linear MCP server can sync

**Date**: 2026-11-29
**Complexity Level**: C1
**Risk Level**: Low
**Priority**: P2
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`.
2. Read the memory slice in your spawn prompt.
3. Read this file completely.
4. Read `agents/common-infrastructure.md`.

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row: "Online board, `connection: mcp`: `board_sync.py init` writes no `team`, but a pull needs it,
so the board cache never syncs even with `LINEAR_API_KEY` set (pull prints `team` is missing; `wake`
prints `board unreachable`)". Registered 2026-11-27 from the T163 review.

**Restated intent**:
> A user who sets up the board with the MCP connection and sets `LINEAR_API_KEY` gets a working board
> cache, with no manual edit of `.claude/board.json`.

**Out of scope**:
- Writing `.claude/board.json` from a pull.
- Changing the `api` or `both` setup, which already store the team's id.

**Requirement Refs**: none in `PRD.md`.

### Requirement Fidelity Gate

- [x] Restated intent confirmed to match the user's request — `auto (Supervisor)`
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (none)

---

## Dependencies & Reachability

**Depends on**: T163 — the missing-key message
**Entry point**: `make_board`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `init` with `mcp` stores the team key as `team_key` and still makes no network request | "writes no `team`" |
| 2 | With the key set and a config that has `team_key` and no `team`, a board command finds the team whose key matches (any letter case) and uses its id | "a pull needs it" |
| 3 | A `team_key` that matches no Linear team fails with one message that names the key and the file | negative case |
| 4 | A config with neither `team` nor `team_key` (written before this fix) fails with a message that says to run `board_sync.py init` again | "pull prints `team` is missing" |
| 5 | A config with `team` set makes no team lookup | no change for `api` and `both` |
| 6 | The API key appears in no message | NFR: the key is never shown |

---

## Evaluation & Acceptance

### Success Criteria

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | the config `init` writes with `mcp`, a key, a fake Linear that lists team `ENG` | `make_board` returns a board for that team id | automated test |
| 2 | `team_key` `NOPE` | `ConfigError` naming `NOPE` | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider tests/test_t383_mcp_team.py tests/test_board_init.py tests/test_board_missing_key.py tests/test_pull_moments.py
```

### Evidence

> **Moved.** See `tasks/TASK_REVIEW_T383.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T383.md`.

---

## Approach

**Pattern reference**: `scripts/board_sync.py` `_fetch_choices` (lists teams through the adapter).
**Vital slice**: `init` stores `team_key`; `make_board` resolves it when `team` is absent.
**Cut list**:
- caching the id (one extra request per command in `mcp` mode only)

---

## Edge Case Checklist

- [ ] a team list entry without `id` or `key` is skipped
- [ ] a network failure during the lookup reads as the usual board error
- [ ] Pin-test pre-flight: `tests/test_board_init.py`, `tests/test_board_missing_key.py`, `tests/test_board_sync_pull.py`
- [ ] Stale references: grep docs for the `board.json` field list

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/board_sync.py` | store `team_key`; resolve it |
| `tests/test_t383_mcp_team.py` | new tests |
| Pre-existing pin tests | those above; narrow only |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/**` | no hook change needed |

---

## Test Plan

Unit tests with a fake Linear adapter; the existing board tests.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Fresh-context `Reviewer: T383`
- [ ] Tests written AND pass
- [ ] Auto verify run
