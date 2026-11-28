# TASK_REVIEW — T384: agent-ws keeps a crate's own target-dir inside the worktree, and `new` survives a `.cargo` file

> Sibling of `tasks/TASK_GUIDE_T384.md`.

---

## Auto decisions

Mode: auto
1. Took T384 under the session loop: it is in Todo, T379 is Done, and the peer session that also claimed it handed it over in a message — RULE: `docs/claude-md/tracks.md` § Session tags
2. Track extended, the Supervisor writes the code in the task's worktree — RULE: `docs/claude-md/tracks.md` § Track rule
Checks: in progress; `.claude/hooks/tests/test_agent_ws_t384.py` 2 tests failed before the `.cargo` guard and pass after it (auto-checked, not /verify)
Memory: not run yet — the task is in progress; the diff-driven pass runs before the run ends
Not done: merge (admin: after the auto verify pass); the target-dir fix waits for the two Advocates; auto verify: not started

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | [test file path(s) — required before Done] |
| Verification command run | ☐ pass / ☐ fail | [paste actual output] |
| Negative cases hold | ☐ pass / ☐ fail | [paste the red run against the prior content, or the mutation diff (`git diff --stat`, non-empty) before each verdict] |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☐ N/A | no companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: a Python script and a Markdown doc |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: a Python script and a Markdown doc |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: a Python script and a Markdown doc |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair.

**BEFORE**: 2026-11-28T15:43:07+07:00, `python3 -m pytest .claude/hooks/tests/test_agent_ws_t384.py -q` on the unchanged script: `2 failed in 0.86s`, `FileExistsError: [Errno 17] File exists: '…/wt-f1/.cargo'`

**AFTER**: [pending]

**DELTA**: [pending]

**WITNESS**: [pending]
