# TASK_GUIDE — T393: board setup never prints or stores a typed API key; every team is read

**Date**: 2026-11-29
**Complexity Level**: C1
**Risk Level**: Medium
**Priority**: P2
**Assigned agent**: common-infrastructure
**Agent guide**: `agents/common-infrastructure.md`

> Medium: a secret reaches a terminal message today.

---

## Requirement (Pillar 1 — Adapt the requirement)

Source: the T383 review round 2 (`tasks/TASK_REVIEW_T383.md`), board row T393: "`board_sync.py init` with
`mcp` echoes the API key when the user types it at the team-key prompt; also open from the T383 review: a
spaced `team_key` is not stripped, only the first 100 teams are read, and the command test is parametrized
over the constant it tests".

**Restated intent**:
> `init` never prints a value the user typed at the team-key prompt, and writes nothing when an answer holds a
> Linear API key. A hand-edited `team_key` with spaces still finds its team. A team beyond the first 100 is
> found. The T383 command test names its commands itself.

**Out of scope**: paging projects or workflow states; the `wake` message for a wrong `team_key`; hooks other
than the Linear adapter.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed (auto (Supervisor), 2026-11-29)
- [x] Every Acceptance Criterion below traces to a line in the Requirement

---

## Dependencies & Reachability

**Depends on**: T383 — merged

**Entry point**: `scripts/board_sync.py` `init` and `resolve_team`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|---|---|
| 1 | `init` with a team key that is not letters and digits exits 2, writes nothing, and no output holds the typed value | "echoes the API key" |
| 2 | `init` with `mcp` and an API key typed as the display name writes nothing and prints no part of the key | "writes nothing when an answer holds a Linear API key" |
| 3 | A `team_key` with spaces around it resolves to its team | "spaced `team_key` is not stripped" |
| 4 | `list_teams` follows every page; a team on page 2 resolves | "only the first 100 teams are read" |
| 5 | The T383 command test lists the commands itself and fails when `TEAM_COMMANDS` changes | "parametrized over the constant it tests" |

---

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q tests/test_t393_board_key_echo.py tests/test_t383_mcp_team.py tests/test_board_init.py tests/test_board_sync_pull.py
```

### Evidence

> Filled in `tasks/TASK_REVIEW_T393.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T393.md`. BEFORE command: `init` with `mcp` and an API key at the team-key prompt.

---

## Approach

**Pattern reference**: `LinearBoard.list_tasks` for paging.

**Vital slice**: the message holds no typed value; one key check on the name; `.strip()`; a page loop.
**Cut list**: paging projects and states.

---

## Files to Change (Predicted)

| File | Change |
|---|---|
| `scripts/board_sync.py` | error text, name check, strip |
| `.claude/hooks/lib/board/linear.py` | page the teams query |
| `tests/test_t393_board_key_echo.py` (new) | AC 1-4 |
| `tests/test_t383_mcp_team.py` | AC 5 |

## Files Must NOT Touch

| File | Reason |
|---|---|
| `PROJECT_KANBAN.md`, `memory/` | Supervisor-only |

---

## Test Plan

Failing tests first, then the code, then the Verification Command and the board suites.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Reviewer run (code-review, security-review)
- [ ] Tests written AND pass, output in `tasks/TASK_REVIEW_T393.md`
