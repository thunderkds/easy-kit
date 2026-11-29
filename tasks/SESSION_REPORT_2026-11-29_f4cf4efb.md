# Session report — 2026-11-29 · session f4cf4efb

**Tag:** `[admin]` · **Ended:** no ticket left for this session to take (the rest are held by other sessions, blocked or waiting for you)

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| T388 (`agent-ws` proof in a real Rust project) | The proof needs a kit update and a settings change in `easy-note-mcp`, which holds uncommitted work | Commit or stash there, update the kit with `agent-ws` on, run one real task in a new session; or name `easy-personal-mcp` as the proof project |

| T162 (online mode stops tracking the board file) | The permission check refused adding T162 to the merge gate's list of authorised tasks | Approve that entry in `.claude/hooks/tests/merge_gate_guard.py`, then say `resume T162` |
| T395 (setup key checks) | The two advisers disagree on the thresholds | Reply `T395: A` (8 characters, team-key cap of 16, 32-run in the name), `T395: B` (16 characters, 32-run in both answers) or `T395: limit` |

## T162 — Online mode stops tracking `PROJECT_KANBAN.md`

**Outcome:** paused: parked (branch `fix/t162-untrack-online-board` at `dadbdaa3`, code at `89318147`, not merged)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1-6 | as `tasks/TASK_GUIDE_T162.md` words them | met in review, not verified | `Reviewer: T162` round 1: all 6 behave as written; verdict FAIL (the guard entry); 2 P2 and 5 P3 to fix on resume (`tasks/TASK_REVIEW_T162.md`) |

## T384 — `agent-ws`: a project's own build folder, and a tracked `.cargo` file

**Outcome:** merged at `cf6ce2d3` (local `main`, not pushed); row Done by the verify close-out; worktree and branch removed

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1-10 | as `tasks/TASK_GUIDE_T384.md` words them | met | `tasks/TASK_REVIEW_T384.md`: `Reviewer: T384` round 6 PASS at `0c7f3334`; auto verify pass at `6d4299ab` |

## T388 — `agent-ws` rollout proof

**Outcome:** paused: parked (branch `docs/t388-rollout-proof` at `c2aabcb5`)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | one real task shows a lease and a build folder on tmpfs | not met | `tasks/TASK_REVIEW_T388.md` on that branch |
| 2 | no `target/` on disk | not met | same |

## T393 — Board setup never prints or stores a typed API key

**Outcome:** merged into local `main` (not pushed); row Done by the verify close-out; worktree and branch removed

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1-5 | as `tasks/TASK_GUIDE_T393.md` words them | met | `Reviewer: T393` PASS at `34843c60`; auto verify pass at `d7a2882f` (`tasks/TASK_REVIEW_T393.md`) |

## T395 — Key checks T393 still misses

**Outcome:** paused: parked (branch `fix/t395-key-checks`, not merged)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| all | no guide yet | not met | draft tests and the two proposals on the branch (`tasks/TASK_REVIEW_T395.md`) |

## Not ready for this session

- Need you first: T133 (your own `/verify`); T217 and T249 (deferred by you), T349 (your choices on its experiment page), T356, T359, T360 (decisions before start).
- Waiting on another ticket: T386, T394, T396.
- Held by other sessions: see the claim folders under `.claude/hooks/.state/claims/`.

## Please check

- `.claude/settings.json` in the main checkout no longer wires the sensitive-path hook: another session reports you asked for that. It is not committed, and that file ships to kit users.
- This session removed another session's main-checkout lock once by mistake and restored it within a minute.
