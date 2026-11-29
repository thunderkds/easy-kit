# TASK_REVIEW — T343: a business or direction change is a stop that stays

> Sibling of `tasks/TASK_GUIDE_T343.md`. Filled by the reviewer at Stage 4/5.

---

## Auto decisions

Mode: auto
1. how the new stop is defined and for which tags — DEBATED: every auto tag, one definition, no Debate decides it, `Paused: unsure — direction change:` (Advocate 1: all auto modes, `Paused: unsure`; Advocate 2: all auto modes, `Paused: parked`; Advocate 3: all auto modes, `Paused: unsure`). The Stop check reads the `Paused: unsure — ` prefix (`.claude/hooks/stop_auto_mode_check.py`) ⚠ decided for you — please review
2. whether to remove any remaining `[admin]` hand-back — DEBATED: remove none and leave the row's clause to you (Advocate 1: keep all, ask the user; Advocate 2: keep all, report the clause as not delivered; Advocate 3: keep all, ask the user on a Todo row) ⚠ decided for you — please review
3. removed two sentences from `skills/resolve-question/SKILL.md` ("Never answer from memory in its place.", "A remembered file is not a Citation; open it.") to fit the new sentence under the size cap; each step's `Done when:` line still asks for opened Citations — RULE: tests/test_skill_codex_cap_t355.py § SC1
Checks: tests `python3 -m pytest tests/test_t343_direction_stop.py` — red before the change: 4 failed, 1 passed (auto-checked, not /verify)
Memory: nothing new
Not done: merge (admin: after the auto verify pass); auto verify: not started; the row's clause "loses the routine hand-backs" (yours: should `[admin]` lose any of `Approved by` on a new project, settings changes, `git pull`, or the second `blocked` verify? `git pull` is the closest and needs a merge-gate change)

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
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: doctrine text only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: doctrine text only |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: doctrine text only |

---

## Demonstration

**BEFORE**: [pending]

**AFTER**: [pending]

**DELTA**: [pending]

**WITNESS**: [pending]
