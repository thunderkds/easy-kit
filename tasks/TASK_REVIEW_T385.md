# TASK_REVIEW — T385: A full test run on `main` fails the same tests as a run by file

> Sibling of `tasks/TASK_GUIDE_T385.md`.

---

## Auto decisions

Mode: auto
1. T385 picked after T379 was parked: first ready ticket by priority and board order; one live session claims T319, T163 and T378 only, another claims none — RULE: `docs/claude-md/tracks.md` § Session tags
Checks: none yet. A probe run is looking for the first test that changes or deletes the working directory. No code is changed, so no test, review or real run has happened (auto-checked, not /verify)
Memory: nothing new (so far)
Not done: the whole task from the probe on; code-review and security-review (no diff yet); merge (admin: after the auto verify pass); auto verify: not started

---
Paused: auto-mode check failed — no test run in memory/event-trace/T385.jsonl — write /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T385" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk Medium, but the trace has no `security-review` Skill call [report 4b3418dae550]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | |
| Verification command run | ☐ pass / ☐ fail | |
| Negative cases hold | ☐ pass / ☐ fail | |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☑ N/A | not run yet |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | test code only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | test code only |
| **UI: Responsiveness at target viewports** | ☑ N/A | test code only |

---

## Demonstration

**BEFORE**: 2026-11-27, unchanged `main` (`0e231a32`), full run: `99 failed, 8323 passed, 5 skipped, 384 subtests passed in 776.21s`.

**AFTER**: pending.

**DELTA**: pending.

**WITNESS**: pending.
