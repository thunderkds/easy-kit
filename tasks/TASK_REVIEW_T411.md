# TASK_REVIEW — T411: `board_sync.py push status` moves the row in local board mode, fails loudly, and knows `closed`

> Sibling of `tasks/TASK_GUIDE_T411.md`. The Evidence rows are filled by the reviewer at Stage 4/5;
> the `verify` row by the auto verify hook only.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | [reviewer] |
| Verification command run | ☐ pass / ☐ fail | [reviewer] |
| Negative cases hold | ☐ pass / ☐ fail | [reviewer] |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [reviewer] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | [reviewer] |
| **Companion score (easy-verifier)** | ☑ N/A | not run: the `score` skill is optional |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: a CLI script change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: a CLI script change |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: a CLI script change |

---

## Demonstration

**BEFORE** (code of `main` at `2697a53f`, run by the Supervisor 2026-12-09T02:23:17Z on a scratch copy of
`PROJECT_KANBAN.md`, no `.claude/board.json`; captured after commit `269dd5c8` existed, from `git show
2697a53f:scripts/board_sync.py`, because the first capture was not taken before the commit):

```
$ push status T411 in-progress
[board] board mode is local (no board in .claude/board.json); nothing to push
exit 0
$ push status T411 bogus
[board] board mode is local (no board in .claude/board.json); nothing to push
exit 0
$ push status T9999 todo
[board] board mode is local (no board in .claude/board.json); nothing to push
exit 0
$ push status T411 closed
[board] board mode is local (no board in .claude/board.json); nothing to push
exit 0
board unchanged
```

**AFTER** (branch `fix/t411-local-push-status` at `269dd5c8`, same scratch board, same time):

```
$ push status T411 in-progress
[board] moved T411 to In Progress
exit 0
$ push status T411 bogus
[board] status must be one of: todo, in-progress, ready-for-review, done, closed
exit 2
$ push status T9999 todo
[board] no row for T9999 in PROJECT_KANBAN.md; nothing moved
exit 1
$ push status T411 done
[board] T411 not moved to Done (Hard-Stop Gates 5 and 6): Gate 5: no `## Evidence` section
exit 1
$ push status T411 closed
[board] moved T411 to Closed (will not do)
exit 0
453:- [~] **T411** — `board_sync.py push status` moves the r...   (first row under `### Closed (will not do)`, line 452)
```

On the real board of this worktree: `python3 scripts/board_sync.py push status T406 todo` printed
`[board] T406 has 2 rows in PROJECT_KANBAN.md (Ready for Review, Ready for Review); nothing moved` (exit 1),
and `push status T411 in-progress` moved this ticket's own row (commit `269dd5c8`).

**DELTA**: In board mode local, `push status` now moves the ticket's row (including to `closed`), and
an unknown ID or state, a duplicated row or a `done` without evidence fails with a `[board]` message and
a non-zero exit instead of a silent exit 0.

**WITNESS**: [reviewer, from `memory/event-trace/T411.jsonl`]
