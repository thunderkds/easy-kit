# TASK_REVIEW — T315: a setup choice makes the sensitive-path hook warn instead of ask

## Auto decisions

Mode: auto

1. ⚠ Scope: no code was written. The guide (2026-11-15) no longer matches `main`, and only you can change an
   Acceptance Criterion or drop the ticket.
   - AC 5 says no tag changes the hook's answer, `[admin]` included.
   - `main` says the opposite since T377 (merged 2026-11-26 at `4b6e842a`, scope confirmed by you): under
     `[admin]` and `[ticket]` the hook does not ask and logs each write; the guard's controls still ask
     (`docs/claude-md/tracks.md` `### Session tags`).
   - The request behind T315 was a prompt during an `[admin]` run. T377 answers that case.
   - AC 3 also depends on T398 (not merged), which changes which control files ask.

Resumed: 2026-11-29 — `T315: drop`

2. T315: drop. The ticket is closed with no code. — RULE: tasks/TASK_REVIEW_T315.md § Auto decisions

Memory: nothing new

## Acceptance Criteria

| # | Criterion | met / not met |
|---|-----------|---------------|
| 1-7 | `tasks/TASK_GUIDE_T315.md` | not met: no code written |
