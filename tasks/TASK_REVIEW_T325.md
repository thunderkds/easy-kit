# TASK_REVIEW — T325: a short yes binds only a question that asks to merge or push the task

> Sibling of `tasks/TASK_GUIDE_T325.md`. Filled by the reviewer at Stage 4/5.

---

## Auto decisions

Mode: auto
1. kept the three other bindings and `_named_tasks` unchanged — RULE: tasks/TASK_GUIDE_T325.md § Requirement (Pillar 1 — Adapt the requirement)
2. which question lets a short yes bind: its last clause names the task and holds `merge` or `push` as its own word — DEBATED: last clause names the task and holds the verb (Advocate 1: the last clause must be a fixed ask form, verb then task; Advocate 2: the last clause names the task and holds the verb; Advocate 3: same as Advocate 2). Picked by AGENTS.md § Karpathy Engineering Principles (Simplicity First): the fixed ask form was not requested. With this choice a last clause such as "Should I revert the merge of T900?" still binds; Advocates 2 and 3 said to write that as a known limit, and `docs/claude-md/tracks.md` now does ⚠ decided for you — please review
3. no Change log line in `site/docs.html` for this task — RULE: tasks/TASK_GUIDE_T325.md § Files to Change (Predicted)
Checks: tests `python3 -m pytest .claude/hooks/tests/test_t325_merge_question.py` — red before the change: 12 failed, 7 passed; reviews security-review — no findings (rescoped to this task's diff) (auto-checked, not /verify)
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
