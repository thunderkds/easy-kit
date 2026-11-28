# Session report — 2026-11-28 · session 13cedc16

**Tag:** `[admin]` · **Ended:** stopped at a clean point after T389 was parked (very long session). Merged in this run: T379, T357, T205. Parked: T389, T361. Ready and unclaimed: T358, T362

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| T389 (the merge gate checks that the merged code is the verified code) | The three advisers disagree on the edges of the rule, and no written rule picks one | Reply `T389: A` (recommended: merged refs and merged sides of a `main` push, Ready for Review tasks only), `B` (also direct commits on `main`) or `C` (also tasks moved to Done but not merged) |
| T361 (learning records state a general rule) | The merge step conflicts with FR-002 and FR-003 of `docs/prd/PRD_self-review.md` | Say whether those two rules may change, or the merge moves into `learn` |

## Not picked

| Ticket | Why |
|--------|-----|
| T358, T362 | Ready; not started: session too long. T358 changes how many agents a question spawns and may need your choice |
| T192, T193 | Session `personal-agentic-claude-7a` merged T192 and holds T193 |
| T384 | Held by session `personal-agentic-claude-c5` (it merged T141) |
| T387 | Held by session `personal-agentic-claude-67` |
| T385 | Parked 2026-11-27: needs your `/verify T385` |
| T163 | Merged 2026-11-27; its row waits for you to move it to Done |
| T388 | Needs a change in another project (rollout) |
| T349, T343, T356, T359, T360, T117, T133, T217 | Need your choice, a brainstorm, a person in the loop, or were deferred by you |
| T351, T381, T162, T315, T325, T237 | Overlap a live or parked branch, or need a direction from you |

## T379 — An opted-in project really uses agent-ws

**Outcome:** merged at `6f6c1dbd`; row Done by the verify close-out; worktree and branch cleaned up

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1-11 | as `tasks/TASK_GUIDE_T379.md` words them | met on a throwaway project | `tasks/TASK_REVIEW_T379.md`; auto verify pass at `e1e26241`; after the merge `180 passed, 2 skipped` (agent-ws and change log tests) |
| row | "one real task shows a lease, a build folder on tmpfs and no `target/` on disk" | not met | follow-up T388 |

Choices made for you, please review: the merge gate counts any path ending `scripts/agent_ws.py`; the real-project proof moved to T388. One adviser read (did not run) that `easy-personal-mcp` build scripts read `rust/target`, which moves to tmpfs: check before you turn it on there.

## T205 — A verify pass counts only for the task's own code

**Outcome:** merged at `599ccea2`; row Done by the verify close-out; worktree and branch cleaned up; the first branch `fix/t205-verify-row-branch` is kept

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | A pass from an unrelated worktree clears no merge or push | met | `.claude/hooks/tests/test_t205_verify_row_branch.py`; auto verify pass at `201b529c` |
| 2 | A working-tree pass counts only when its commit is the task's own branch code | met, stricter when the board row names no branch | same file; `Reviewer: T205` round 3 PASS at `7bdbec7f` |
| 3 | The same rule binds the minimal-track line and the user's `/verify` line | met | same file |
| 4 | The refusal names the task, the branch and the verified commit | met | same file; verify run step 6 |
| 5 | A pass at the task branch head still clears, also after report-only commits | met, with newly refused shapes recorded | `tasks/TASK_REVIEW_T205.md` Known limits |
| 6 | Nothing refused before is allowed now | met | reviewer rounds 1-3 and the security check found no case |

Choices made for you, please review: no new field in the run record, so the board title is not fully built; the merged-ref check is T389; no change log line for this ticket. A kept, diverged old branch now refuses while its task is not Done. After the merge on `main`: 1026 gate and site tests pass, 1 older failure (the gate allowlist pin).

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

## T389 — What a merge brings in is the verified code

**Outcome:** paused: parked (branch `fix/t389-merged-ref`, not merged)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1-3 | Refuse a ref past the pass, an older commit, and the push that carries it | not met | `.claude/hooks/tests/test_t389_merged_ref.py`: 6 failed, 5 passed on the unchanged gate |
| 4-7 | No legitimate merge newly refused; clear refusal | not met | no code written; `tasks/TASK_REVIEW_T389.md` holds the three options |

## T357 — One "minimum you need to know" page on the site

**Outcome:** merged at `c58cd5fa`; row Done by the verify close-out; worktree and branch cleaned up; the first branch `feat/t357-start-page` is kept

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | Exactly five topic sections, in order | met | `tests/test_t357_start_page.py` |
| 2 | No other topic section | met | same file |
| 3 | `index.html` and `README.md` link to it | met | same file; the home link is at the bottom of the page, easy to miss |
| 4 | Every statement agrees with the doctrine | met | `Reviewer: T357` round 3 PASS at `12e221ac` |
| 5 | `theme.css` only, nothing external, no sideways scroll | met | auto verify pass at `73dbfca0` |

Choices made for you, please review: the home page link is at the bottom, so no existing words were cut. Not fixed: code chips look spaced out (older site style), and the live address in the README was not requested before a deploy.

## Also in this run

- You then sent "just continous the work [admin]"; it was read as a yes to rebuild the T205 and T357 branches. Old branches were kept.
- In the first part of the run I started on T379 before the Debate said to leave it; "continue [admin]" then resumed T379 and T205.
- The `[admin]` push goes to the remote `origin`, which is another repository than `main` tracks. Nothing is pushed.
