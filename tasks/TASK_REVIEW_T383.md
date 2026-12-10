# TASK_REVIEW — T383: A board set up for the Linear MCP server can sync

> Sibling of `tasks/TASK_GUIDE_T383.md`.

---

## Auto decisions

Mode: auto
1. Took T383 after moving T163, merged with an auto verify pass, to Done — RULE: `docs/claude-md/tracks.md` § Session tags
2. `init` stores the team key and a board command looks the id up; no request is added to `init` — RULE: `tasks/TASK_GUIDE_T383.md` § Acceptance Criteria
3. The lookup runs only for `pull`, `create` and `triage`, so an offline write is still queued (round 1 P1) — FACT: scripts/board_sync.py:97 "TEAM_COMMANDS = (\"pull\", \"create\", \"triage\")  # the commands that send the team id"
4. Round 2 open findings (one P2 test weakness, three P3) are not fixed on this branch; they are registered in T393, because a code change after the review pass needs a third review round — SAFER OPTION: merge the reviewed code as it is ⚠ decided for you — please review
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_t383_mcp_team.py tests/test_board_init.py tests/test_board_missing_key.py tests/test_pull_moments.py` — `59 passed, 6 subtests passed`; reviews — `Reviewer: T383` round 1 FAIL at `0d5be3d8`, round 2 PASS at `695c0dfe`; `code-review` Skill by the Supervisor over both rounds: no P0 or P1 left; real run — reviewer's probe with a replaced network: `pull` exit 0, offline `push comment` queued; full smoke suite not run (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A lookup added to a shared factory broke the offline queue (T383, 2026-11-29)" (committed on main)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session a96bda18-dad5-4cf4-9813-fc8c861ca4f1, commit b5e1731d21c96321ac34453d91b1e6863d79720a, log .claude/verify-runs/T383-b5e1731d21c9.log)

---
Closed: row moved to Done 2026-11-29 — auto verify pass (session a96bda18-dad5-4cf4-9813-fc8c861ca4f1, commit b5e1731d21c96321ac34453d91b1e6863d79720a); Gates 5 and 6 checked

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

## Reviewer findings — round 2

Reviewer: T383, fresh context, commit `695c0dfe4217ed75d53060707ec6548bc40cd9fb`, diff `main...695c0dfe4217ed75d53060707ec6548bc40cd9fb`.
Method: `skills/code-review/SKILL.md` followed by hand (one reviewer, all personas). No network: `urllib.request.urlopen` was replaced, and the real `LinearBoard` adapter ran. Probes and mutations ran on a copy in the session scratchpad. No fix was applied and nothing was committed (caller's instruction). Risk Low, so no security review.

**Verdict: PASS.** No P0, no P1. Open: one P2, three P3.

**Scope**: as round 1.
Lane check: `lane: C1, 3 files, 324 lines, EXCEEDS (lines 324 > 250); unpredicted: tasks/TASK_GUIDE_T383.md` (138 of the lines are the guide itself).
Entry point `make_board`: found, reachable. Startup-reads check: N/A (DDR-0011). Stale-reference sweep: no stale wording found (`docs/prd`, `docs/claude-md`, `site/`, `README.md`, module docstring).
Conditional reviewers: adversarial and over-engineering ran (no over-engineering finding); performance: one extra request per `pull`/`create`/`triage` in `mcp` mode, accepted by the guide's cut list; security, migration, API, UX not run or not applicable.

### Round 1 findings

| # | Round 1 | State | Proof on `695c0dfe` |
|---|---------|-------|---------------------|
| 1 | P1: offline `push`/`decide` lost in `mcp` mode | **Fixed** | `team_key` config, network error, 503 and 429: `push status`, `push comment`, `decide` exit 0, outbox 1, 2, 3; request is the write itself, no `Teams`; back online `flush` sends 3. 401: same result as a config with `team` (`push` exit 1, `decide` queues). The 3 `offline_write` tests are red on the `0d5be3d8` code |
| 2 | P2: no successful command and no `BoardError` lookup test | **Partly fixed** | The failed-lookup test exists (`pull` offline). The command test stubs `pull`/`create`/`triage`; the rest is finding 5 |
| 3 | P3: API key shown when `team_key` holds it | **Fixed** | `team_key` = key, and key inside other text: ``no Linear team has the key '[redacted]'`` |
| 4 | P3: only the first 100 teams are read | **Open** | `.claude/hooks/lib/board/linear.py:285` unchanged, not in the cut list. Failing input: the matching team is not in the first 100 returned; `pull` says `no Linear team has the key` |

`TEAM_COMMANDS` is complete: only `list_tasks`, `create_task` and `_label_ids` read `self.team`; they are reached by `pull`, `triage`, `create`. `push`, `flush`, `decide`, `update` do not read it. With the real adapter online, `pull`, `triage`, `create` sent team id `t-1`.

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

5. `tests/test_t383_mcp_team.py:123`, confidence 100. The test is parametrized over `sync.TEAM_COMMANDS`, the constant under test, so a command removed from it also removes its test case.
   - Failing input: set `TEAM_COMMANDS = ("pull", "triage")`, run the file: `19 passed`. Set `("pull", "create")`: `19 passed`. `create` or `triage` would then send an empty team id from an `mcp` config.
   - Removing `pull` is red (`2 failed`), but through tests of other behaviour.
   - Action: write the list in the test (`["pull", "create", "triage"]`).

### P3 — Optional

6. `scripts/board_sync.py:717-718`, confidence 100. In `mcp` mode the team lookup runs before `create` reads its draft.
   - Failing input: `team_key` config, Linear unreachable, `create --guide bad.md` (no title or fields). Got exit 1, `[board] create failed: cannot reach Linear (network error).` A config with `team` gives exit 2, `the draft is missing: ...; nothing created` (the docstring's promise, `scripts/board_sync.py:37`).
   - A valid draft gets the same short message, without ``a create cannot be queued; nothing was written``. Nothing is written in either case.
7. `scripts/board_sync.py:131`, confidence 100. A hand-edited `team_key` is not stripped. Failing input: `"team_key": " eng "` with team `ENG` present: ``no Linear team has the key 'eng'`` (the message strips the spaces, so it names a key that exists). `init` strips, so only a hand edit does this. Action: `.strip()` on `wanted`.

(Open from round 1: finding 4, P3.)

### Needs validation

None.

### Notes, not counted (behaviour also on `main`, outside this diff)

- `scripts/board_sync.py:633`: `init` with `mcp`, the API key typed at the team-key prompt: exit 2, nothing written, and the message echoes the key (`the team key 'lin_api_...' gives a task-ID pattern board.json would reject`). `main` has the same line. It touches AC 6; worth a follow-up task.
- `.claude/hooks/lib/board/moments.py` `_failure_reason`: with the key set, a wrong `team_key` or a config with neither field still reads `board unreachable` at `wake`; only `board_sync.py pull` names the cause. The guide forbids hook changes.

### Acceptance Criteria (round 2)

1 to 5: met (new tests, plus probes with the real adapter). 6: met for every message the new code builds; see the first note for the older `init` line.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | Round 2 (`695c0dfe`): `tests/test_t383_mcp_team.py` (AC 1-6, 20 tests). On a scratch copy, `TEAM_COMMANDS` added so the file collects: `main`'s `board_sync.py` → `20 failed` (some, such as AC 5, only because `resolve_team` is absent there); round 1 code `0d5be3d8` → `9 failed, 11 passed`. Gap: finding 5 |
| Verification command run | ☑ pass / ☐ fail | Round 2: `python3 -m pytest -q -p no:cacheprovider tests/test_t383_mcp_team.py tests/test_board_init.py tests/test_board_missing_key.py tests/test_pull_moments.py` → `59 passed, 6 subtests passed in 14.72s` |
| Negative cases hold | ☑ pass / ☐ fail | Round 2, mutations on a scratch copy: drop `pull` `2 failed`; add `push` `3 failed`, `decide` `2 failed`, `flush` `1 failed`, `update` `1 failed`; no `resolve_team` call `5 failed`; resolve for every command `3 failed`; no casefold `6 failed`; no id guard `1 failed`; no early return `1 failed`; no redaction `1 failed`; empty tuple `2 failed`; restored `20 passed`. **Survived**: drop `create` `19 passed`, drop `triage` `19 passed` (finding 5, P2). Offline probes of round 1 findings 1 and 3 now hold |
| verify | ☑ pass | auto-run by hook, session a96bda18-dad5-4cf4-9813-fc8c861ca4f1, commit b5e1731d21c96321ac34453d91b1e6863d79720a, log .claude/verify-runs/T383-b5e1731d21c9.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | Reviewed the 3 changed files, the Linear adapter, pull moments. Other modules skipped: unchanged and not callers |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Not run in full (caller: only tests that touch the change). Round 2: every `tests/*.py` that names `board_sync`: `448 passed, 6 subtests passed in 178.57s`; `.claude/hooks/tests/test_merge_gate_my_tasks.py` and `test_merge_gate_push_scope.py`: `144 passed in 33.08s` |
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

**Round 2 (`695c0dfe`)**, replaces the DELTA's last clause. AFTER: replaced `urlopen`, `pull` → exit 0, `[board] pulled 1 tasks: PROJECT_KANBAN.md and 1 guides written`; Linear unreachable, `push comment` → exit 0, `board unreachable: queued comment`. DELTA: A user who sets up the board with `mcp` and sets `LINEAR_API_KEY` can pull the board cache, and offline writes are queued. WITNESS: fresh-context reviewer `Reviewer: T383`, 2026-11-29.
