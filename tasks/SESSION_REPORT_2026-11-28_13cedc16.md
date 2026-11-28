# Session report — 2026-11-28 · session 13cedc16

**Tag:** `[admin]` · **Ended:** stopped at a clean point after "continue [admin]" (very long session). Ready but not started: T192, T384, T358, T362, T141

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| T357 (start page) | Verify passed; the merge conflicts in `site/docs.html` with T379, and updating the branch is refused while other tickets are parked | Approve rebuilding the branch on today's `main` |
| T205 (a verify pass counts only for the task's own code) | `merge_gate_guard.py` overlaps T379; same refusal | The same approval |
| T361 (learning records state a general rule) | The merge step conflicts with FR-002 and FR-003 of `docs/prd/PRD_self-review.md` | Say whether those two rules may change, or the merge moves into `learn` |

## Not picked

| Ticket | Why |
|--------|-----|
| T385 | Parked 2026-11-27: needs your `/verify T385` |
| T163 | Merged 2026-11-27; its row waits for you to move it to Done |
| T387 | Held by another live session |
| T388 | Needs a change in another project (rollout) |
| T389 | Depends on T205 |
| T349, T343, T356, T359, T360, T117, T133, T217 | Need your choice, a brainstorm, a person in the loop, or were deferred by you |
| T351, T381, T162, T315, T325, T237, T193 | Overlap a parked or live branch, need a direction from you, or wait for T192 |

## T379 — An opted-in project really uses agent-ws

**Outcome:** merged at `6f6c1dbd`; row Done by the verify close-out; worktree and branch cleaned up

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1-11 | as `tasks/TASK_GUIDE_T379.md` words them | met on a throwaway project | `tasks/TASK_REVIEW_T379.md`; auto verify pass at `e1e26241`; after the merge `180 passed, 2 skipped` (agent-ws and change log tests) |
| row | "one real task shows a lease, a build folder on tmpfs and no `target/` on disk" | not met | follow-up T388 |

Choices made for you, please review: the merge gate counts any path ending `scripts/agent_ws.py`; the real-project proof moved to T388. One adviser read (did not run) that `easy-personal-mcp` build scripts read `rust/target`, which moves to tmpfs: check before you turn it on there.

## T205 — A verify pass counts only for the task's own code

**Outcome:** paused: parked (branch `fix/t205-verify-row-branch` at `ae0535a1`, not merged)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1-6 | as `tasks/TASK_GUIDE_T205.md` words them | tests pass on the branch; not reviewed or verified | 1365 passed, 2 expected failures |

## T361 — A learning record states a general principle and when it applies

**Outcome:** paused: parked (branch `fix/t361-general-principle` at `32c69ab2`, not merged)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | The format requires `## General principle` and `## Applies when`; example and stub hold both | met | `tests/test_t361_general_principle.py` |
| 2 | `learn` Step 5 lists both and rejects an empty or restated one | met | same file |
| 3 | The `docs/solutions/` format keeps both sections | met | same file |
| 4 | `self-review` proposes one merged record, written only on approval | not met | parked |
| 5 | An approved merge supersedes and deletes nothing | not met | parked |
| 6 | `self-review` stays user-started, one miner, size cap | not met | its test calls the unbuilt merge step |

## T357 — One "minimum you need to know" page on the site

**Outcome:** verify pass at `995850a1`; paused: parked on a merge conflict (branch `feat/t357-start-page` at `033a48f1`, not merged)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | Exactly five topic sections, in order | met | `tests/test_t357_start_page.py` |
| 2 | No other topic section | met | same file |
| 3 | `index.html` and `README.md` link to it | met | same file; the home link sits below `<main>`, not in view on first load |
| 4 | Every statement agrees with the doctrine | met | `Reviewer: T357` round 2 PASS at `422bac57` |
| 5 | `theme.css` only, nothing external, no sideways scroll | met | same test file; widths in `tasks/TASK_REVIEW_T357.md` |

Choices made for you, please review: the home page link is at the bottom, so no existing words were cut. The verify run noted two small things that are not fixed: a stray header line on phones, and the page does not say that the close-out also checks evidence and the report. Two older site tests fail with and without this change.

## Also in this run

- In the first part of the run I started on T379 before the Debate said to leave it; "continue [admin]" then resumed T379 and T205.
- The `[admin]` push goes to the remote `origin`, which is another repository than `main` tracks. Nothing is pushed.
