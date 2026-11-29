# TASK_REVIEW — T394: `board_view.py` cases left open by the T362 review

---

## Auto decisions

Mode: auto
1. Code and tests were written before this task guide, against Hard-Stop Gate 1; the guide was written next, before any review — RULE: `AGENTS.md` § Permanent Rules ⚠ decided for you — please review
2. R2-P3-3 (watch note wording) and P3-9 (card height) stay open: the board row does not name them — RULE: `tasks/TASK_GUIDE_T394.md` § Requirement
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_t394_board_view_cases.py tests/test_t362_board_view.py` — `45 passed`; reviews — pending; real run — old and new script rendered the same cards for the main checkout's board (350 pieces, 0 differ) (auto-checked, not /verify)
Memory: pending
Not done: merge (admin: after the auto verify pass); auto verify: running (T182)

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t394_board_view_cases.py`, `tests/test_t362_board_view.py`: `45 passed in 7.51s` |
| Verification command run | ☑ pass | `45 passed in 7.51s` |
| Negative cases hold | ☑ pass | Same two files before the change: `13 failed, 32 passed in 41.43s` |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☑ N/A | no companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No CSS or markup structure changed. Old and new script on the current board: 350 `<article` pieces each, 0 differ |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | `PAGE` and its style block are not touched by the diff |
| **UI: Responsiveness at target viewports** | ☑ N/A | `PAGE` and its style block are not touched by the diff; the T362 run covered 375, 768 and 1280 |

---

## Demonstration

**BEFORE** (2026-11-29, before any implementation commit; the new tests on the old script):
`13 failed, 32 passed in 41.43s`, for example `assert ['[T7](tasks/x.md)', 'T008'] == ['T7', 'T008']`.

**AFTER**: `45 passed in 7.51s`.

**DELTA**: A board row with a stray backtick, a glob, a plain row shape or a linked Blocked ID now shows as written.

**WITNESS**: the Supervisor ran both (auto-checked, not /verify).
