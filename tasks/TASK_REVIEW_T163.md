# TASK_REVIEW — T163: a pull without LINEAR_API_KEY says so

> Sibling of `tasks/TASK_GUIDE_T163.md`.

---

## Auto decisions

Mode: auto
1. Track extended — RULE: `docs/claude-md/tracks.md` § Track rule (more than one session or agent: a reviewer spawn, three tasks at once).
2. Ran T163 beside T319 and T192; it shares no file with a live branch — RULE: `docs/claude-md/tracks.md` § Session tags (up to 3 tickets).
3. The new line shows only for a `linear` board; another adapter keeps "board unreachable" — FACT: tasks/TASK_GUIDE_T163.md:31 "When a pull moment's pull fails because the key is missing"
4. The pull still runs; the key is checked only to word the warning after it fails — SAFER OPTION: the gate decision and pull behaviour stay as they are, and no message is parsed.
6. Reviewer P2-1 (the network test never reached the network) fixed: the test board names a `team`, and the test now requires `cannot reach Linear` from the pull — RULE: `AGENTS.md` § Hard-Stop Gates (Supervisor-level — not skippable by any rationale). P2-2 (`init` with `mcp` writes no `team`, also on `main`) registered as T383; P3 left.
5. `RUNBOOK.md:156` still names the old limit: it is the record of what an earlier release shipped — SAFER OPTION: a release record is not rewritten.
Checks: tests `cd tests && python3 -m unittest test_board_missing_key` — `Ran 4 tests`, `OK`; verification command — `39 passed, 6 subtests passed`; tests that name the board pull: `704 passed, 6 subtests passed`; reviews: code-review inline — no P0 or P1, one P2 (`scripts/pull_moment.py:11`, `docs/claude-md/pipeline-stages.md:227` and `skills/craft-spawn-prompt/SKILL.md:18` quote only the `board unreachable` line; not fixed, `pipeline-stages.md` is on a live branch), lane check `lane: C1, 3 files, 104 lines, FITS`; Stage 4 reviewer on `f697e13`: PASS (no P0 or P1; P2 2, P3 1), P2-1 fixed after it; second reviewer on `7c00c0e`: PASS (one new P3: the test proxy is the fixed port 9); real run `pull_moment.py wake` on a `linear` board with no key — printed `LINEAR_API_KEY is not set — using cache (0 unsynced)` (auto-checked, not /verify)
Memory: `memory/learnings.md` — "The full test suite fails about 100 tests on `main` that pass when run by file (2026-11-27)"
Not done: merge (admin: after the auto verify pass); auto verify: not started

## Reviewer findings

Reviewer: T163, fresh context, commit `f697e13039534e5b5a7bf54ff681bb279ae5ed7c`, diff against `main`.
Method: code review by hand (this reviewer had no Skill tool). Tests and probes ran on a `git archive` export in the session scratchpad, deleted afterwards. Risk Low, so no security review.

**Verdict: PASS.** No P0 and no P1 in the diff. Two P2 and one P3 follow.

**Acceptance Criteria**

1. Met. The new line is inside `if connection == "mcp":` (`scripts/board_sync.py`). It is a literal string with `export LINEAR_API_KEY=...`. The `api` and `both` paths are unchanged, and the test shows no such line for them.
2. Met. Probe, `linear` board, no key and empty key: `pull_moment.py wake` printed `LINEAR_API_KEY is not set — using cache (0 unsynced)`, exit 0.
3. Met in behaviour. Probe with `team` set, a key set and a dead proxy: pull said `cannot reach Linear (network error)` and wake printed `board unreachable — using cache (0 unsynced)`. The new test does not prove this (finding 1).
4. Met. `_failure_reason` only tests `not os.environ.get("LINEAR_API_KEY")` and returns constant strings. The init line interpolates nothing. A probe secret appeared in no stdout or stderr. The 401 path is not in the diff: with a key set, the line stays `board unreachable`.

**Gate decisions: no change.** `pull_cache` still returns `None` on success and a non-empty string on failure. `load_config` does not raise. The merge gate uses the string only in a stderr line and in `notes`, which it appends to the reason only when `blockers` is not empty. A `local` board printed nothing. A `fake` board with no key still read `board unreachable`.

**Edge cases:** empty key counts as missing; a failed pull with no key on a timeout also names the key, which is correct because that pull cannot succeed without it. The key is checked after the pull, not before it as the guide's Approach prefers; the output is the same and no message is parsed.

**Runs**

- Verification command: `39 passed, 6 subtests passed in 3.49s`.
- New test file against `main`'s `moments.py` and `board_sync.py` (red run): `4 failed, 4 passed, 2 subtests passed`; the failures are the AC1 and AC2 subtests.
- `tests/test_board*.py`, `test_merge_gate_my_tasks.py`, `test_merge_gate_review_filter.py`, `test_plugin_names.py`: `286 passed, 3 errors, 6 subtests passed`. The 3 errors are in `test_plugin_names.py`: `git ls-files` exit 128, because the export is not a git repository.
- The full smoke suite was not run by this reviewer. Its row below is still open.

**Findings**

1. P2, test: `tests/test_board_missing_key.py`, `PullNamesTheMissingKey`. The config has no `team`, so with a key set `make_board` stops at ``pull failed: `team` is missing from .claude/board.json`` before any request. The AC3 test never reaches the dead proxy, so Success Criterion 2 is not exercised by it. It would stay green if network failures were worded wrongly only after `make_board`. Fix: add `"team": "x"` to that config.
2. P2 for this task (pre-existing on `main`, not caused by this diff; worth its own task, possibly P1 there): `init` with `mcp` writes `board`, `connection`, `me`, `status_map`, `id_pattern`, `git_auto_status` and no `team`. `make_board` requires `team`. Probe with the exact config `init` wrote and a key set: wake printed `board unreachable — using cache (0 unsynced)`, and `board_sync.py pull` printed ``[board] pull failed: `team` is missing from .claude/board.json.`` So the new init line is necessary but not sufficient: a user who sets the key still cannot sync, and the pull moment blames the board. No Acceptance Criterion covers `team`.
3. P3, docs: `scripts/pull_moment.py:11`, `docs/claude-md/pipeline-stages.md:227` and `skills/craft-spawn-prompt/SKILL.md:18` still name only the `board unreachable` line (also noted in the inline review).

## Reviewer findings, round 2

Reviewer: T163, fresh context, commit `7c00c0e5bd97bc953f17763ffcb812c04cedb14a`, diff against `main`.
Method: code review by hand (this reviewer had no Skill tool). Tests and probes ran on `git archive` exports in the session scratchpad, deleted afterwards. Risk Low, so no security review.

**Verdict: PASS.** No P0, P1 or P2 in the change since round 1. One P3 follows.

**Change since `f697e13`:** the only code change is `tests/test_board_missing_key.py`. The test board now names a `team`, and the network case first runs `board_sync.py pull`, then requires `cannot reach Linear` and no key in its output. `moments.py` and `board_sync.py` are as reviewed in round 1.

**The network case reaches the network (round 1 finding 1 is closed)**

- Recorder probe: with the dead proxy port replaced by a local listener, the listener received `CONNECT api.linear.app:443 HTTP/1.1` twice (the direct pull and `wake`), and the test passed.
- Remove `team`: red (``pull failed: `team` is missing``).
- Make `_failure_reason` blame the key although it is set: red (`board unreachable` line not found).
- Change the transport's network error text: red (`cannot reach Linear` not found).
- Add the key to that error text: still green, as expected, because `board_sync.py` replaces the key with `[redacted]` before printing. No key reaches the output.

**Runs**

- Verification command: `39 passed, 6 subtests passed`.
- New test file, 5 repeats: `Ran 4 tests`, `OK` each time. With an outer `ALL_PROXY`, `NO_PROXY=*` and `LINEAR_API_KEY` set: exit 0.
- The 17 test files that name `board_sync`, `pull_moment` or `moments`: `699 passed, 2 failed, 3 errors, 6 subtests passed`. The 5 are in `test_auto_mode.py`, `test_tracks.py` and `test_plugin_names.py`. Those three files give the same names and counts on a `main` export (`2 failed, 232 passed, 3 errors`); the output shows `fatal: not a git repository`, because an export has no git data.
- `git diff main...7c00c0e5 --check`: clean.
- Full smoke suite: no result. This reviewer started it and stopped it before the end (about a third done after 6 minutes). Its row below is still open.

**Findings**

1. P3, test: `DEAD_PROXY` is the fixed port 9. On a host where something listens there, the pull can fail with another message and the new assertion goes red. Nothing listened on this host. No change needed now.

Still open from round 1: finding 2 (`init` with `mcp` writes no `team`; the notes above say it is registered as T383) and finding 3 (three files quote only the `board unreachable` line).

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_board_missing_key.py` (AC 1-4); red before the change: `Ran 4 tests`, `FAILED (failures=4)`; the strengthened network test red before its fix: `FAILED (failures=1)`, the pull said `team` is missing |
| Verification command run | ☑ pass | `python3 -m pytest -q tests/test_board_missing_key.py tests/test_pull_moments.py tests/test_board_init.py` (through `uv run --with pytest`): `39 passed, 6 subtests passed` |
| Negative cases hold | ☑ pass | red run above; `api` and `both` print no new line; a network failure with a key set still reads `board unreachable`; the key is in no output |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `moments.pull_cache` and its callers (`pull_moment.py`, the merge gate), `board_sync.init`, the tests that name them |
| Full smoke suite still green (no regression) | ☑ pass | no regression, but the suite is not green on `main` either: full run on the branch `102 failed, 8322 passed`, on unchanged `main` `101 failed, 8319 passed`; the one extra failure, `test_agent_ws_t345.py::test_daemon_left_by_a_build_does_not_keep_the_slot`, is a timing test that passed when its file ran alone (the failing files run alone: 8 failures, the same IDs on both) |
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
