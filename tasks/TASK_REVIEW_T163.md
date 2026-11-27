# TASK_REVIEW — T163: a pull without LINEAR_API_KEY says so

> Sibling of `tasks/TASK_GUIDE_T163.md`.

---

## Auto decisions

Mode: auto
1. Track extended — RULE: `docs/claude-md/tracks.md` § Track rule (more than one session or agent: a reviewer spawn, three tasks at once).
2. Ran T163 beside T319 and T192; it shares no file with a live branch — RULE: `docs/claude-md/tracks.md` § Session tags (up to 3 tickets).
3. The new line shows only for a `linear` board; another adapter keeps "board unreachable" — FACT: tasks/TASK_GUIDE_T163.md:31 "When a pull moment's pull fails because the key is missing"
4. The pull still runs; the key is checked only to word the warning after it fails — SAFER OPTION: the gate decision and pull behaviour stay as they are, and no message is parsed.
5. `RUNBOOK.md:156` still names the old limit: it is the record of what an earlier release shipped — SAFER OPTION: a release record is not rewritten.
Checks: tests `cd tests && python3 -m unittest test_board_missing_key` — `Ran 4 tests`, `OK`; verification command — `39 passed, 6 subtests passed`; tests that name the board pull: `704 passed, 6 subtests passed`; reviews: code-review inline — no P0 or P1, one P2 (`scripts/pull_moment.py:11`, `docs/claude-md/pipeline-stages.md:227` and `skills/craft-spawn-prompt/SKILL.md:18` quote only the `board unreachable` line; not fixed, `pipeline-stages.md` is on a live branch), lane check `lane: C1, 3 files, 104 lines, FITS`; Stage 4 reviewer: pending; real run `pull_moment.py wake` on a `linear` board with no key — printed `LINEAR_API_KEY is not set — using cache (0 unsynced)` (auto-checked, not /verify)
Memory: nothing new
Not done: merge (admin: after the auto verify pass); auto verify: not started

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_board_missing_key.py` (AC 1-4); red before the change: `Ran 4 tests`, `FAILED (failures=4)` |
| Verification command run | ☑ pass | `python3 -m pytest -q tests/test_board_missing_key.py tests/test_pull_moments.py tests/test_board_init.py` (through `uv run --with pytest`): `39 passed, 6 subtests passed` |
| Negative cases hold | ☑ pass | red run above; `api` and `both` print no new line; a network failure with a key set still reads `board unreachable`; the key is in no output |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `moments.pull_cache` and its callers (`pull_moment.py`, the merge gate), `board_sync.init`, the tests that name them |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | running; the 704 tests that name the board pull passed |
| **Companion score (easy-verifier)** | ☑ N/A | not run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: message text only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: message text only |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: message text only |

---

## Demonstration

**BEFORE** (2026-11-27T11:21:37Z, `main` code, a `linear` + `mcp` board with no key, `pull_moment.py wake`): `board unreachable — using cache (0 unsynced) | exit 0`

**AFTER** (branch code, same probe): `LINEAR_API_KEY is not set — using cache (0 unsynced) | exit 0`

**DELTA**: A user with an MCP-only setup now learns that the missing key, not the network, stops the board sync.

**WITNESS**: the Supervisor of this session, 2026-11-27T11:21:37Z; trace in `memory/event-trace/T163.jsonl`.
