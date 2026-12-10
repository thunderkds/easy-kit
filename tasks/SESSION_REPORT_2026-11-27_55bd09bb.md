# Session report — 2026-11-27 · session 55bd09bb

**Tag:** `[admin]` · **Ended:** the Supervisor stopped the loop with ready tickets left (very long session; both tickets wait for the user)

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| T379 | `main` moved (T380, T163) and edits the same lines; the merge gate refused the rebase | Say yes to rebuilding the branch on the new `main` by re-applying its diff, or run `git -C ../wt-t379 rebase main` yourself |
| T385 | Auto verify answered `blocked` (SKIP, not counted as docs-only); the one retry was not run: the permission check refused resetting the result (`Undermining Oversight`) | Run `/verify T385` |

## T379 — an opted-in project really uses agent-ws

**Outcome:** paused: parked, not verified, not merged (branch `fix/t379-agent-ws-wiring`, `9c1d7ed1`)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---|---|---|
| 1 | An opted-in session gets the note (new, run --, script path) | met | test_agent_ws_t379.py; live headless session quoted it |
| 2 | Stage 3 doc and agent template say to use new and run -- | met | docs/claude-md/pipeline-stages.md, templates/general-agent-template.md |
| 3 | hook-bash warns on git worktree add and bare cargo builds, wired by the opt-in overlay only | met | test_agent_ws_t379.py; lib/agent-ws-hooks.json |
| 4 | hook-bash never blocks; silent for other commands and mentions | met | test_agent_ws_t379.py; reviewer probe, 48 inputs |
| 5 | Install yes writes 4 hooks, no removes them | met | tests/test_agent_ws_installer_t353.sh: 34 passed |
| 6 | A crate one folder down builds on tmpfs, no target/ on disk | met | test_agent_ws_t345.py; review Demonstration |
| 7 | new --branch and cleanup_task.py remove worktree, branch, build folder, lease | met | test_agent_ws_t379.py; review Demonstration |
| 8 | Clean-up still refuses unmerged, dirty, untracked, live process | met | test_agent_ws_t379.py |
| 9 | The merge gate counts a test run through run --, and not the other forms | met | test_agent_ws_t379.py |
| 10 | Docs, site, installer text and PRD describe it | met | docs/agent-ws.md, site/docs.html |
| 11 | One real run shows lease, tmpfs folder, no target/, new to clean-up | met on a throwaway project only | review Demonstration, commit 78837837 |

## T385 — a full test run fails the same tests as a run by file

**Outcome:** verify `blocked`; parked, not merged (branch `fix/t385-suite-pollution`, `3e8ab0ed`)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---|---|---|
| 1 | The polluting test is named, with evidence | met | review: Result against the Acceptance Criteria, AC 1 |
| 2 | It leaves state as found; a new test fails if not | met | tests/test_cwd_guard_t385.py |
| 3 | A full run fails only tests that also fail by file | met on c3e1fee2 | 13 failed, 8490 passed; the same 13 fail by file |
| 4 | Each test that fails alone has cause and wait | met | review: AC 4 table |

## Not done and side effects

- Nothing was merged or pushed.
- Registered: T384, T385, T386.
- Not started: every other ticket. T319, T163 and T378 are held by another session.
- `/tmp` hit its per-user quota during the run; the largest folder (11 GB) belonged to an `easy-personal-mcp` session and was not touched.
- A headless `claude` run warned that the sign-in could end on 2026-11-27.
- `tasks/T379-agent-ws-subdir.patch` is still untracked in the main checkout; its content is in the T379 branch.
