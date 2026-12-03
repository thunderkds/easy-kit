# TASK_REVIEW — T410: Auto verify, the merge gate and the close-out work from a ticket's own linked worktree

> Sibling of `tasks/TASK_GUIDE_T410.md`.

---

## Auto decisions

Mode: auto
1. `--start` in the own worktree takes that worktree's board row for the one ticket as Ready for Review — RULE: `tasks/TASK_GUIDE_T410.md` § Approach (decision D1, option A, settled by the owner 2026-12-03)
2. the pass survives the committed row move, the main checkout's copy of the hook does the run, and T410 is on the gate's allowlist — RULE: `tasks/TASK_GUIDE_T410.md` § The owner's answers of 2026-12-03 (T1, T2, T3)
3. the close-out moves the row on the board the run was started from, and on no other — DEBATED: A, the board of the start (Advocate 1: A; Advocate 2: A; Advocate 3: A) ⚠ decided for you — please review
4. a plugin install and a worktree with no board file start nothing from the worktree — RULE: `tasks/TASK_GUIDE_T410.md` § The owner's answers of 2026-12-03 (T2: "If it is missing, nothing starts")
5. a pass of the user's own `/verify` still ends with any board change — RULE: `tasks/TASK_GUIDE_T410.md` § The owner's answers of 2026-12-03 (T1 covers the close-out's own note only)
6. no merge and no push — RULE: `tasks/TASK_GUIDE_T410.md` § Acceptance Criteria (AC 11) and the owner's request ("No merge, and push nothing")
Checks: OPEN
Memory: `memory/decisions.md` "T410: evidence of a ticket counts from two checkouts", its line in `memory/MEMORY.md`, a note in the T203 entry of `memory/decisions.md`, and the merge-gate learning in `memory/learnings.md` corrected
Not done: merge (yours, after your sign-off on the exact code commit); push (yours); auto verify: not started yet

## Owner's sign-off (AC 11)

None yet. The owner signs off on the exact code commit before its merge.

## What was refused during the work

- A throwaway probe script (an inline heredoc with git commands): `[hook:pre_bash] Auto-mode gate — cannot push/merge: • cannot tell: the command may run git push, merge or pull in a hidden form …`. Not run in any form, as the owner ordered.
- A real run in this worktree of `stop_auto_verify.py --start T410` and `--start T389` (both expected to refuse) with a print of `evidence_roots`: refused by the Claude Code auto mode classifier, "[Destructive or Unwanted Actions]". Not run in another form. The real behaviour is shown by the end-to-end tests only.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t410_own_worktree_evidence.py` (AC 1-10, T1-T3, the edge cases). With the four older files of the guide's command: `443 passed in 271.68s (0:04:31)`, 2026-12-03 |
| Verification command run | ☑ pass | the guide's command, run on the code of this commit before one comment in `stop_auto_verify.py` was rewrapped: `443 passed in 271.68s (0:04:31)` |
| Negative cases hold | ☑ pass | first run of the new file before any hook change: `57 failed, 29 passed`; the three messages of the requirement came from the real hooks. AC 8 cases: `test_ac8_*`, `test_ac2_*`, `test_t1_*` |
| verify | ☐ pass / ☐ fail / ☐ N/A | |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `main...HEAD`: 5 hook files and their readers. `scripts/lane_check.py`: `lane: C3, 12 files, 1146 lines, FITS; unpredicted: tasks/TASK_GUIDE_T410.md, tests/test_auto_verify.py` (at `c736d1a5`; the second file is in the guide's pin-test row) |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | OPEN: runs on this commit |
| **Companion score (easy-verifier)** | ☑ N/A | not run: the `score` skill is optional |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: a hook change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: a hook change |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: a hook change |

---

## Demonstration

**BEFORE**: the new test file on the hooks of `main`, 2026-12-03, before the first implementation commit: `57 failed, 29 passed`. The real hooks printed: "this checkout is a linked worktree; auto verify starts only from the main checkout's board"; "T951 has no passed auto verify committed on feat/t951"; "Gate 5: no test run in …/T951.jsonl".

**AFTER**: the same file passes in full; `test_ac7_a_whole_ticket_from_its_own_worktree` takes one ticket from Ready for Review to Done and to a merge the gate allows, with every step in the worktree.

**DELTA**: a ticket worked in its own linked worktree can be verified, closed out and merged without hand edits of the board, the trace or a record.

**WITNESS**: the Supervisor session of 2026-12-03; the reviewer's own run is under "Review" below.

## Supervisor's own review, 2026-12-03 (at `c736d1a5`)

`code-review` and `security-review` were applied by the Supervisor to `main...HEAD`, in the session that wrote the code, with no sub-tasks. No P0, P1 or P2 finding. Two checklist cases had no test (a worktree with no board file; two worktrees with one folder name): added. The independent view is the fresh reviewer's.
