# Session report — 2026-11-29 · session 32a8e83b

**Tag:** `[admin]` · **Ended:** no ticket ready for this session and none running in it. Other sessions still work T390, T394 (busy) and T343 (waiting) when this was written.

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| None parked by this session | | |

### Open items parked by other sessions (read from the board, 2026-11-29)

| Ticket | Needs from you |
|--------|----------------|
| T385 (about 97 tests fail on `main`; blocks T386) | run `/verify T385` |
| T389 (merge gate does not check the merged code is the verified code) | choose the rule; A is recommended |
| T162 (online board file out of git) | approve adding T162 to `.claude/hooks/tests/merge_gate_guard.py` |
| T237 (merge gate with a missing online board) | say yes or no to two pins over gate code, then `resume T237` |
| T117 (select packs) | reply `T117: ok` or `T117: Codex required` (blocks T396) |
| T382 (sensitive-path hook gaps; blocks T397) | `resume T382` |
| T395 (board setup key checks) | choose `T395: A`, `T395: B` or `T395: limit` |
| T351 (separate release repo) | reply `T351: yes` or name another repo, then add a push-token secret |
| T358 (question fan-out) | accept the measured cost, or log in `gh` |
| T361 (general learning records) | may `PRD_self-review.md` FR-002 and FR-003 change? |
| T381 (three hook gaps) | do you want three safety gates loosened, in a session you watch? |
| T388 (agent-ws proof run) | turn agent-ws on in `easy-note-mcp`, or name `easy-personal-mcp` |
| T378 (Blocked, sensitive-path hook speed) | choose how to go on, from its row |

### Not started, and why

| Ticket | Needs from you |
|--------|----------------|
| T315 (setup choice: sensitive-path hook warns) | still wanted? The hook was removed from `.claude/settings.json` today, and T382 holds the same file |
| T356 | choose what the middle track drops |
| T359 | name what the PM role owns |
| T360 (C3, High) | a brainstorming session: it pulls against T341 and issue #95 |
| T349 | your choices on the experiment artifact |
| T133 | a `/verify` pass by you |
| T249 | its row says another account runs it |
| T217 | deferred: `easy-memory-mcp` is private |
| T387 (Ready for Review, passed) | reply `merge T387 [admin]`; it started without the tag |

## Facts to know

- Nothing was pushed. `origin` is the public kit repo and local `main` is far ahead of it; earlier sessions left that release to you.
- The uncommitted `.claude/settings.json` no longer wires `pre_tool_sensitive_path.py`. Session `d46ccdc8` ran a script that removed it from 44 project checkouts; another session relayed that you asked for it. This session did not touch the file.
- With that uncommitted file, three site tests fail on `main`: `test_quick_reference_counts_match_source`, `test_quick_reference_strip_has_four_cells_whose_numbers_match_source` (`agent_ws.py` has no row in the hook table) and `test_every_stop_names_a_real_wired_hook_in_a_comment_beside_it` (the removed hook).

## T163 — a pull that fails for a missing key says so (close-out only)

**Outcome:** moved to Done by the Supervisor; it was merged at `2cee4b99` in an earlier session.

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | as `tasks/TASK_GUIDE_T163.md` words them | met | `tasks/TASK_REVIEW_T163.md` `verify` row, pass at `bd0e854a` |

## T383 — a board set up for the Linear MCP server can sync

**Outcome:** merged at `b227500f` (local `main`, not pushed)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | `init` with `mcp` stores `team_key` and makes no request | met | `tests/test_t383_mcp_team.py` `test_ac1_*` |
| 2 | A command finds the team by key, any letter case | met | `test_ac2_*` |
| 3 | An unknown key fails with one message naming key and file | met | `test_ac3_*` |
| 4 | No `team` and no `team_key` says to run `init` again | met | `test_ac4_*` |
| 5 | A config with `team` makes no lookup | met | `test_ac5_*` |
| 6 | The API key appears in no message | met | `test_ac6_*`; one older echo path in `init` was registered as T393 and merged by another session |

## T362 — local-mode live board view

**Outcome:** merged at `0f61fdc3` (local `main`, not pushed)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | One command writes a self-contained page, `reports/board.html` by default, `--out` changes it | met | `tests/test_t362_board_view.py` `test_ac1_*` |
| 2 | Sections in board order, with cards and folded details | met, with one open defect (T394: an odd number of backticks) | `test_ac2_*`; screenshots in `tasks/TASK_REVIEW_T362.md` |
| 3 | Done and Closed folded, open work open | met | `test_ac3_*` |
| 4 | `--watch` follows edits and the page reloads | met; a reload closes opened details | `test_ac4_*` |
| 5 | Only the output file is written; the board is refused as output | met | `test_ac5_*` |
| 6 | Board text escaped, no script, no network | met | `test_ac6_*`; reviewer fuzz |
| 7 | A missing board gives one error line, exit 2 | met | `test_ac7_*` |
| 8 | Listed in `MANIFEST`; `site/docs.html` says how to run it | met | `test_ac8_*` |

## T391 — the UI check never takes its phone screenshot with easy-ui (minimal track)

**Outcome:** merged at `acc87543` (local `main`, not pushed)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | The skill says easy-ui gives one desktop viewport and no 375px image | met | `tests/test_t391_easy_ui_viewport.py`; record in `tasks/MINIMAL_LOG.md` |
