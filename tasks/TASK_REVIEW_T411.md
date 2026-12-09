# TASK_REVIEW — T411: `board_sync.py push status` moves the row in local board mode, fails loudly, and knows `closed`

> Sibling of `tasks/TASK_GUIDE_T411.md`. The Evidence rows are filled by the reviewer at Stage 4/5;
> the `verify` row by the auto verify hook only.


## Auto decisions

Mode: auto
1. A local `push status <ID> done` without Gate 5/6 evidence is refused (exit 1, the gaps named, file unchanged), with no force flag — DEBATED: refuse (Advocate 1: refuse, exit 1, name the gaps, no bypass; Advocate 2: keep the refusal, no force flag; Advocate 3: refuse, the smallest safe thing, no new code) ⚠ decided for you — please review
2. `done` calls `auto_closeout.evidence_gaps` only, not `record_gaps` (that one needs a verify run's head and session, which a CLI call has none of) — RULE: tasks/TASK_GUIDE_T411.md:123 "If reuse needs more than a thin call, stop and ask the brain before widening scope." The question goes to the brain under `Not done:`.
3. The state is checked before the board-mode branch, and only `push status` leaves the local no-op — RULE: tasks/TASK_GUIDE_T411.md:122 "validate the state and the ID first in `main()`/`push()`, then branch on board mode"
4. `closed` maps online to `Canceled` unless `status_map` names one — RULE: tasks/TASK_GUIDE_T411.md:124 "add `\"closed\": \"Closed\"` to `STATUS_SECTIONS` and `\"Closed\": \"Canceled\"` to `DEFAULT_BOARD_NAMES`"
5. A write error prints `[board] push status failed: ...; nothing moved` and removes the temp file — RULE: tasks/TASK_GUIDE_T411.md:135 "Atomic write (temp file + `os.replace`) under the same lock as auto close-out; a failure leaves the file unchanged"
6. Two pin tests changed: `test_local_mode_does_nothing` loses its `push status` case, and the stdlib-import pin allows `auto_closeout` and `auto_mode` — RULE: tasks/TASK_GUIDE_T411.md:151 "Pre-existing pin tests | `tests/test_board_push.py::test_local_mode_does_nothing` (narrow, above)."
Checks: tests `python3 -m pytest tests/test_t411_board_push_local.py tests/test_board_push.py tests/test_board_sync_pull.py -q` — 116 passed (red first: 21 failed, 3 passed); full suite at 269dd5c8 — 4 failed, 9690 passed (2 also fail on `main` 2697a53f, 1 was this change's stdlib pin, fixed in d38f29ee, 1 order-dependent: passes alone and as its file); reviews `code-review` and `security-review` by `Reviewer: T411` on d38f29ee; real run `python3 scripts/board_sync.py push status T411 in-progress` — printed `[board] moved T411 to In Progress` (auto-checked, not /verify)
Memory: memory/decisions.md — T411 entry (`### 2026-12-09 — T411: local push status moves the board row; a local done keeps Gates 5 and 6`); the `memory/MEMORY.md` index line waits for the merge (the merge gate allows no `memory/MEMORY.md` change after the reviewed commit)
Not done: merge (yours); auto verify: running (T182); the brain decides whether a local `done` should also check `record_gaps` (AC 8 names it)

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
