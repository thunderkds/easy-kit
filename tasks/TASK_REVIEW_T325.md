# TASK_REVIEW — T325: a short yes binds only a question that asks to merge or push the task

> Sibling of `tasks/TASK_GUIDE_T325.md`. Filled by the reviewer at Stage 4/5.

---

## Auto decisions

Mode: auto
1. kept the three other bindings and `_named_tasks` unchanged — RULE: tasks/TASK_GUIDE_T325.md § Requirement (Pillar 1 — Adapt the requirement)
Checks: tests `python3 -m pytest .claude/hooks/tests/test_t325_merge_question.py` — red before the change: 12 failed, 7 passed (auto-checked, not /verify); implementation waits for the Debate
Memory: nothing new
Not done: merge (admin: after the auto verify pass); auto verify: not started
Paused: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report ffe9d81980d6]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | [test file path(s) — required before Done] |
| Verification command run | ☐ pass / ☐ fail | [paste actual output] |
| Negative cases hold | ☐ pass / ☐ fail | [paste the red run] |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☐ N/A | not run: optional tool; code-review and security-review run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: hook and doctrine only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: hook and doctrine only |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: hook and doctrine only |

---

## Demonstration

**BEFORE**: `python3 -m pytest .claude/hooks/tests/test_t325_merge_question.py -q -p no:cacheprovider` at `54425536`, 2026-11-28T23:35:20Z → `12 failed, 7 passed in 2.68s` (the row example "T900 passed verify. Should I wait?" + `yes [admin]` is allowed).

**AFTER**: [pending]

**DELTA**: [pending]

**WITNESS**: [pending]
