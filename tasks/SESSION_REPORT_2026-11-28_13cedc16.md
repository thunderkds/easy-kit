# Session report — 2026-11-28 · session 13cedc16

**Tag:** `[admin]` · **Ended:** stopped at a clean point (long session; every further merge would be refused). Not started though ready: T358, T362, T141

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| T357 (start page) | Auto verify passed; the merge gate refused: it counts T205, T357, T379 and T387 as held by this session (cap of 3), and T379 has no verify result | Type `resume T379 and T205 [admin]`; after the T357 merge, move its row to Done |
| T361 (learning records state a general rule) | The merge step conflicts with two locked rules of `docs/prd/PRD_self-review.md` (FR-002, FR-003) | Say whether those two rules may change, so `/self-review` merges records on every run, or the merge moves into `learn` |

## Not picked

| Ticket | Why |
|--------|-----|
| T379, T205 | Unfinished work of sessions that ended 2026-11-27. A 3-adviser Debate (3 of 3) said the loop picks only Todo tickets. To have them finished: `resume T379 and T205 [admin]` |
| T385 | Parked yesterday: needs your `/verify T385` |
| T163 | Merged yesterday; its row waits for you to move it to Done |
| T387 | Held by another live session |
| T192, T193 | `site/docs.html` and doctrine edits overlap the unfinished T379 branch; T193 needs T192 first |
| T351, T381, T162, T315, T325, T237 | Edit files that T379, T205 or T387 are changing |
| T349, T343, T356, T359, T360, T117, T133, T217 | Need your choice, a brainstorm, a person in the loop, or were deferred by you |
| T358 | Needs a cost measurement before merge; `skills/resolve-question/SKILL.md` is 2 bytes under its size cap |

## Merge block

The merge gate checks every Ready for Review row. T379 is there with no verify result. The one merge tried (T357) was refused first on the loop's cap of 3 held tickets.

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

**Outcome:** verify pass at `995850a1`; paused: parked (branch `feat/t357-start-page` at `0a2e12d5`, not merged)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | Exactly five topic sections, in order | met | `tests/test_t357_start_page.py` |
| 2 | No other topic section | met | same file |
| 3 | `index.html` and `README.md` link to it | met | same file; the home link sits below `<main>`, not in view on first load |
| 4 | Every statement agrees with the doctrine | met | `Reviewer: T357` round 2 PASS at `422bac57` |
| 5 | `theme.css` only, nothing external, no sideways scroll | met | same test file; widths in `tasks/TASK_REVIEW_T357.md` |

Choices made for you, please review: the home page link is at the bottom, so no existing words were cut. The verify run noted two small things that are not fixed: a stray header line on phones, and the page does not say that the close-out also checks evidence and the report. Two older site tests fail with and without this change.

## Also in this run

- Before the Debate I had started on T379; I undid my one edit to its report. T205's tests were run, nothing there changed.
- The `[admin]` push goes to the remote `origin`, which is another repository than `main` tracks. Nothing is pushed.
