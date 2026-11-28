# TASK_REVIEW — T383: A board set up for the Linear MCP server can sync

> Sibling of `tasks/TASK_GUIDE_T383.md`.

---

## Reviewer findings

Reviewer: T383, fresh context, commit `0d5be3d897940467bfc5e1b27162f00b4f9f4682`, diff `main...0d5be3d897940467bfc5e1b27162f00b4f9f4682`.
Method: `skills/code-review/SKILL.md` followed by hand (one reviewer, all personas). No network: `urllib.request.urlopen` was replaced, and the real `LinearBoard` adapter ran. Probes and mutations ran on copies in the session scratchpad. No fix was applied and nothing was committed (caller's instruction). Risk Low, so no security review.

**Verdict: FAIL.** One P1, one P2, two P3.

**Scope**: `scripts/board_sync.py`, `tests/test_t383_mcp_team.py`, the guide; callers and readers: `.claude/hooks/lib/board/linear.py`, `.claude/hooks/lib/board/moments.py`, `scripts/pull_moment.py`.
Lane check: `lane: C1, 3 files, 252 lines, EXCEEDS (lines 252 > 250); unpredicted: tasks/TASK_GUIDE_T383.md` (138 of the lines are the guide itself).
Entry point `make_board`: found, reachable. Startup-reads check: N/A (the Supervisor wrote the code, DDR-0011).
Conditional reviewers: adversarial and over-engineering ran (no over-engineering finding); performance: one extra request per command in `mcp` mode, the guide's cut list accepts it; security skipped (Risk Low, caller's instruction); migration, API, UX not applicable.

### P0 — Must Fix

None.

### P1 — Should Fix

1. `scripts/board_sync.py:111` (with `:124` and `:706`), confidence 100. **In `mcp` mode, `push` and `decide` lose the write when Linear is unreachable.** `make_board` now makes a network request (the team lookup) before `push()` or `decide()` runs. Their outbox handling is never reached.
   - Failing input: the config `init` writes with `mcp` (`team_key`, no `team`), `LINEAR_API_KEY` set, network down (`URLError`), then `board_sync.py push comment ENG-1 green "tests pass"`.
   - Got: `[board] push failed: cannot reach Linear (network error).`, exit 1, outbox 0 lines.
   - Same config with `team` set: `[board] board unreachable: queued status for ENG-1 (1 unsynced); run `board_sync.py flush` later`, exit 0, outbox 1 line (run with `push status ENG-1 ready-for-review`).
   - Same loss for `push status` and `decide`, and for HTTP 503 and 429. With 401, `decide` no longer queues either (`decide()` appends on `BoardAuthError`, but is not reached).
   - Breaks FR-009/FR-010 and NFR-004 (`docs/prd/PRD_online-board.md`), the module docstring (`scripts/board_sync.py:16-18`) and `site/docs.html:4177` ("an outbox for writes made offline"). On `main` this config could not push at all, so no working setup regresses; the setup this task makes usable has no offline queue.
   - Action: resolve the team only where it is used (`list_tasks`, `create_task` and its labels: `pull`, `triage`, `create`). `push`, `decide`, `flush` and `update` do not read `self.team`. Add a test: `team_key` config, dead network, `push comment` exits 0 and queues one entry.

### P2 — Recommended

2. `tests/test_t383_mcp_team.py:90`, confidence 100. No test runs a successful board command from a `team_key` config, and no test makes the lookup fail as a `BoardError`. The guide's edge case "a network failure during the lookup reads as the usual board error" is untested, which is why finding 1 passes. The one command-level test raises `RuntimeError`.

### P3 — Optional

3. `scripts/board_sync.py:127`, confidence 100. AC 6 does not hold for one input. `secret` is still `None` while `make_board` runs, so the redaction at `:727-728` is skipped.
   - Failing input: `.claude/board.json` with `"team_key"` equal to the value of `LINEAR_API_KEY`, then `pull`.
   - Got: ``[board] pull failed: no Linear team has the key 'lin_api_SECRETtestkey0123456789'; check `team_key` in .claude/board.json.``
   - It needs a hand edit: `init` refuses a key with `_` (its own pre-existing message at `:624` also echoes it). Action: redact the key inside `_team_id`, or leave the value out of the message when it equals the key.
4. `scripts/board_sync.py:124`, confidence 75. `TEAMS_QUERY` asks for `teams(first: 100)` with no next page. Failing input: a workspace where the team with `team_key` is not among the first 100 returned; the command says `no Linear team has the key`. `init` with `api` has the same limit.

### Needs validation

None.

### Acceptance Criteria (run with the real adapter and a replaced `urlopen`)

1. Met. `init` with `mcp` wrote `"team_key": "eng"`, no `team`; requests during init: none.
2. Met when Linear answers. `pull` from that config: exit 0, requests `Teams`, `Issues` (filter team id `t-1`), `Docs`; typed `eng` and `ENG`. On `main`: ``pull failed: `team` is missing``. See finding 1 for the unreachable case.
3. Met. `NOPE`: exit 2, one line, ``no Linear team has the key 'NOPE'; check `team_key` in .claude/board.json``.
4. Met. Neither key: exit 2, ``run `python3 scripts/board_sync.py init` again``, no request.
5. Met. `team` set: requests `Issues`, `Docs`; no lookup.
6. Met for every message built from a request failure (network, 401, 429, 503, unknown exception). Not met for the hand-edited config in finding 3.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | `tests/test_t383_mcp_team.py` (AC 1-6, 12 tests); red against `main`'s `board_sync.py`: `11 failed, 1 passed` (the 1 is AC 5, unchanged behaviour). Gap: finding 2 |
| Verification command run | ☑ pass / ☐ fail | `python3 -m pytest -q -p no:cacheprovider tests/test_t383_mcp_team.py tests/test_board_init.py tests/test_board_missing_key.py tests/test_pull_moments.py` → `51 passed, 6 subtests passed in 12.86s` |
| Negative cases hold | ☐ pass / ☑ fail | 7 mutations of a scratch copy of `board_sync.py` (AC1 drop `team_key`; AC2 no casefold; AC2 no id guard; AC3 key in message; AC4 old message; AC5 always look up; AC6 echo exception text) were each red: `7 failed`, `3 failed`, `1 failed`, `1 failed`, `4 failed`, `1 failed`, `1 failed`; restored: `12 passed`. Fail because of the probes in findings 1 and 3 |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | Reviewed the 3 changed files, the Linear adapter, pull moments. Other modules skipped: unchanged and not callers |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Not run in full (caller: only tests that touch the change). Every `tests/*.py` that names `board_sync`: `440 passed, 6 subtests passed`; `.claude/hooks/tests/test_merge_gate_push_scope.py` and `test_merge_gate_my_tasks.py`: `144 passed` |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☑ N/A | Not run by this reviewer |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☑ N/A | No UI |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☑ N/A | No UI |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☑ N/A | No UI |

---

## Demonstration

**BEFORE**: recorded before the implementation commit, `tasks/TASK_REVIEW_T163.md` finding 2 (verbatim): "Probe with the exact config `init` wrote and a key set: wake printed `board unreachable — using cache (0 unsynced)`, and `board_sync.py pull` printed ``[board] pull failed: `team` is missing from .claude/board.json.``"

**AFTER**: reviewer's probe on `0d5be3d8` (replaced `urlopen`): `pull` → exit 0, `[board] pulled 1 tasks: PROJECT_KANBAN.md and 0 guides written`.

**DELTA**: A user who sets up the board with `mcp` and sets `LINEAR_API_KEY` can pull the board cache while Linear is reachable; offline writes are not yet queued (finding 1).

**WITNESS**: fresh-context reviewer `Reviewer: T383`, 2026-11-29.
