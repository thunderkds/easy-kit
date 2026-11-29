# TASK_REVIEW — T394: `board_view.py` cases left open by the T362 review

---

## Auto decisions

Mode: auto
1. Code and tests were written before this task guide, against Hard-Stop Gate 1; the guide was written next, before any review — RULE: `AGENTS.md` § Permanent Rules ⚠ decided for you — please review
2. R2-P3-3 (watch note wording) and P3-9 (card height) stay open: the board row does not name them — RULE: `tasks/TASK_GUIDE_T394.md` § Requirement
3. Round 1 findings are all fixed on the branch, then reviewed again — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4
4. Sensitive-path hook, not asked under `[admin]`: one Bash call named `.env` as test text (`**.env** is secret`); no such file was read or written — RULE: `docs/claude-md/tracks.md` § Admin tag
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_t394_board_view_cases.py tests/test_t362_board_view.py` — `45 passed`; reviews — pending; real run — old and new script rendered the same cards for the main checkout's board (350 pieces, 0 differ) (auto-checked, not /verify)
Memory: pending
Not done: merge (admin: after the auto verify pass); auto verify: running (T182)

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t394_board_view_cases.py`, `tests/test_t362_board_view.py`: `45 passed in 7.51s`. Reviewer round 1 at `8effe876`: `45 passed in 6.59s`; gaps in R1-P2-3 and R1-P3-1 |
| Verification command run | ☑ pass | `45 passed in 7.51s`. Reviewer round 1 at `8effe876`: `45 passed in 6.59s` |
| Negative cases hold | ☐ pass / ☑ fail | Reviewer round 1: R1-P1-1 (Blocked rows dropped), R1-P1-2 (bold marks kept), R1-P2-1, R1-P2-2. BEFORE reproduced (new tests, old script): `13 failed, 32 passed in 24.14s` |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | The 5 files of `main...8effe876`, the board template, the two current boards and 876 board revisions in git history |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Reviewer round 1: full suite not run (run limited to touched tests). The two task files: `45 passed`; `tests/test_companion_doctrine.py tests/test_board_triage.py` (they read every task guide): `33 passed in 1.56s` |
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

---

## Review: round 1

Reviewer: independent QA reviewer, fresh context. Commit `8effe876d4586e657e44acef11b5079ff8c7d7ca`, diff `main...8effe876`.

**Verdict: FAIL** (2 P1, 3 P2, 3 P3).

Lane check: `lane: C1, 4 files, 282 lines, EXCEEDS (lines 282 > 250); unpredicted: tasks/TASK_GUIDE_T394.md` (warn-only).
Entry point `scripts/board_view.py`: present. Stale-reference sweep (`site/docs.html` "Board page" entry): no changed claim. Startup-reads check: N/A, no implementer spawn report in the repo.
Reviewers: correctness, testing, maintainability, standards, adversarial, performance, over-engineering. Security review skipped (Risk Low); untrusted-text check: 30000 random boards, 0 tags or attributes outside the card set. `ux-evaluate` skipped: no markup or CSS change. No fixes applied (the caller forbade changes).

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | pass for the guide's two stray shapes | Backslash-end span, lone backtick, letter-letter backtick keep the span. Other stray shapes still split, as on `main` (R1-P2-3) |
| 2 | pass as worded, fallback still untested | `>Risk: High</span>` test fails with holding and fallback both removed (`2 failed`). The `if not clear:` branch removed: `45 passed` (R1-P2-3) |
| 3 | **partly** | `*` bullet, `T5`, `ENG-170` rows show; `Review the plan` is no task. `- [ ] UTF-8 handling in the reader` is a task (R1-P2-2) |
| 4 | **fail** | Globs keep stars; several bold texts that `main` cleaned now keep stars (R1-P1-2) |
| 5 | pass | 20000 openers 0.011 s, 80000 openers 0.044 s |
| 6 | pass for the named cases, new regression | Linked ID, `—`, `-`, second header pass. The header fix drops task rows (R1-P1-1) |
| 7 | pass | CLI watch run: `board_view: not rewritten: cannot write out/page.html: Permission denied`, then recovery; no temp file left; unreadable board names the board; Ctrl-C rc 0; tab-and-space `Last updated` shows no note |
| 8 | pass | Old and new script: worktree board 346 cards, main checkout board 349 cards, whole page equal; `parse` equal on all 876 board revisions |

### P0 — Must Fix

None.

### P1 — Should Fix

| # | File:line | Finding | Failing input (old to new) | Conf. | Action |
|---|-----------|---------|----------------------------|-------|--------|
| R1-P1-1 | `scripts/board_view.py:114-115` | Regression: any non-table line under Blocked makes the next `\|` row a "header", and every later row is dropped with no warning until another separator. This includes valid Markdown (a row indented by one space, a row without a leading pipe) and common hand edits (blank line, comment) | After header and separator: `\| T1 \| a \|`, ` \| T2 \| b \|`, `\| T3 \| c \|`: `T1, T3` to `T1`. Blank line right after the separator, then T1, T2: `T1, T2` to none. `<!-- rows below -->` there: the same. T1, blank, T2, blank, T3: `T1, T2, T3` to `T1` | 100 | Treat a `\|` row as a header only when the next line is a separator (or drop the row just before a separator). Add these inputs as tests |
| R1-P1-2 | `scripts/board_view.py:33` | Regression, breaks AC4: bold marks now stay when the text starts with `.`, ends with `,`, or holds another `**` | `**.env** is secret`, `**.claude/settings.json** changed`, `**.NET** port`, `**...and** more`, `**Fixed,** then`, `**guard src/**/x** now`: `main` dropped the bold marks, the branch shows them | 100 | Narrow the three rules. The `.` rule and the `,` rule each cover the tested globs alone (removing either one alone leaves the glob tests green), so keep at most one, tied to the glob shape; stop the pair only at a further opener, not at any `**` (suggestion, not run). Add these inputs as tests and keep the 20000-opener test |

### P2 — Recommended

| # | File:line | Finding | Failing input | Conf. | Action |
|---|-----------|---------|---------------|-------|--------|
| R1-P2-1 | `scripts/board_view.py:44-64` | Regression: a closed triple-backtick span now counts as unclear, so its `\|` splits the field | ``- [ ] **T1** — Use ```a \| b``` here \| C1``: `main` title holds `a \| b` and one field `C1`; branch title ``Use <code></code>`a``, extra field ``b``` here`` | 100 | Read a run of 3 or more backticks as one delimiter; add the test |
| R1-P2-2 | `scripts/board_view.py:26-27` | New false tasks, against AC3: any word shaped like a tracker ID at the start of a plain checklist line | `- [ ] UTF-8 handling in the reader`, `SHA-256 check`, `GPT-4 trial`, `ISO-8601 dates` become tasks; `- [ ] T394's follow-up` gives card `T394` titled `'s follow-up`; `- [ ] T5: colon` is titled `: colon`. `main` showed none of them | 100 | Require a dash, `\|` or end of line after a bare ID; add `UTF-8` as a negative test |
| R1-P2-3 | `scripts/board_view.py:61-62`, `tests/test_t394_board_view_cases.py:36` | The fallback branch still has no test (the board row's finding): `if False:` in place of `if not clear:` gives `45 passed`. The branch is also why a closed span splits when the stray backtick has another shape (same as `main`) | Untested need: ``A `tick \| C1 \| see `x` `` (a stray in an unrecognised shape before a later span). Still split: ``Run `a \| b`, the tick` mark``, `` the 5` mark``, `` the `tick mark``, `` (`) mark`` | 100 | Add a test with the "untested need" input; either widen the stray shapes or state the limit in the guide |

### P3 — Optional

| # | File:line | Finding | Failing input | Conf. |
|---|-----------|---------|---------------|-------|
| R1-P3-1 | `scripts/board_view.py:26` | The bare-ID end guard has no test | `(?![\w-])` removed: `45 passed` apart from the file-copy setup; no test feeds `T5a` or `ENG-170-b` | 100 |
| R1-P3-2 | `scripts/board_view.py:37,109` | `LINK` is quadratic on many `[` in a Blocked first cell, and a URL with parentheses leaves a `)` | 8000 `[`: 0.40 s (`main` 0.000 s); `[T7](http://x/a_(b))` shows `T7)` | 100 |
| R1-P3-3 | `tests/test_t394_board_view_cases.py:96,100` | The watch test reads a line with no time limit, so a missing message would hang the run instead of failing it (read from the code) | watch loop that prints nothing on a failed write | 75 |

### Needs validation

None.
