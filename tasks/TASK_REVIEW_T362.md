# TASK_REVIEW — T362: Local-mode live board view

> Sibling of `tasks/TASK_GUIDE_T362.md`. Everything here is **filled by the reviewer at Stage
> 4/5** — it is deliberately NOT in the guide, because the implementing agent re-reads the guide on
> every turn and never fills these two sections.
>
> Consumers resolve each section **guide first, this file second** (`.claude/hooks/lib/guide_sections.py`):
> a legacy guide that still carries these sections inline keeps working unchanged, and a stray
> review file can never override an inline section.

---

## Auto decisions

Mode: auto
1. The page is a script that writes a static file, with `--watch` and no web server or port — SAFER OPTION: the smallest surface that follows board edits ⚠ decided for you — please review
2. In watch mode the page reloads every 15 seconds and closes opened details; the page says so, and no script is added — RULE: `tasks/TASK_GUIDE_T362.md` § Acceptance Criteria
3. The requirement fidelity gate, the task breakdown and the guide were signed by the Supervisor — RULE: `docs/claude-md/tracks.md` § Admin tag
4. Round 2 open findings (two P2: an odd number of backticks splits a closed code span, and its test cannot fail; seven P3) are not fixed on this branch and are registered as a follow-up ticket, because a code change after the review pass needs a third review round — SAFER OPTION: merge the reviewed code as it is ⚠ decided for you — please review
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_t362_board_view.py` — `28 passed`; reviews — `Reviewer: T362` round 1 FAIL at `0d268584`, round 2 PASS at `61fb1cbd`; `code-review` Skill by the Supervisor over both rounds: no P0 or P1 left; real run — `python3 scripts/board_view.py` on this repo's board wrote `reports/board.html`, screenshots at 375, 768 and 1280 show board order and no sideways scroll; full suite not run on this branch, and two site tests fail the same way on `main` (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A DOM-order test cannot see the order on screen (T362, 2026-11-29)" (committed on main)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session fb67b07a-b645-43c7-8fcd-8e16243e467a, commit 2a1bdfbf189958e366888470a00a825c15610fc9, log .claude/verify-runs/T362-2a1bdfbf1899.log)

---
Paused: done not moved — Gate 6: the `UI: Visual regression` row has no reason; Gate 6: the `UI: Responsiveness` row has no reason

## Evidence

Round 2, commit `61fb1cbdaab45efedd2c151165ccbdbf68305702`. Screenshot directory (called `<shots2>` below):
`/tmp/claude-1000/-home-hungnguyenhuu-workspace-pets-personal-agentic-claude/32a8e83b-1f79-4829-a480-98fdbc2b8410/scratchpad/t362r2.Yj0LC5/shots`

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | `tests/test_t362_board_view.py`, 28 tests (10 new in the fix). One gap: the odd-backtick fallback is not tested (R2-P2-2) |
| Verification command run | ☑ pass / ☐ fail | `python3 -m pytest -q -p no:cacheprovider tests/test_t362_board_view.py` printed `28 passed in 4.90s` (commit `61fb1cbd`) |
| Negative cases hold | ☑ pass / ☐ fail | Mutations on a temp copy (each replaced text asserted present once): 15 of 16 turned the suite red (`order: 1` back, clamp all titles, ID not escaped, data-task not escaped, no `[X]`, linked Blocked row dropped, stars not stripped from Blocked ID, no double-backtick span, old bold rule, old Last updated rule, no watch note, mode 0644, float interval, no KeyboardInterrupt catch, generic read error). Survivor: odd-backtick fallback removed, `28 passed` (R2-P2-2). CLI run: missing and unreadable board rc 2 with one line; `--out` as board path, `..` path, absolute path, symlink, hard link rc 2 with board unchanged; `--interval` nan, inf, 1e999, 0, -1, abc, 3601 rc 2; Ctrl-C after the path line 60 of 60 rc 0; short escape fuzz of 40399 boards, 0 unexpected tags or attributes |
| verify | ☑ pass | auto-run by hook, session fb67b07a-b645-43c7-8fcd-8e16243e467a, commit 2a1bdfbf189958e366888470a00a825c15610fc9, log .claude/verify-runs/T362-2a1bdfbf1899.log — pass; done not moved: Gate 6: the `UI: Visual regression` row has no reason; Gate 6: the `UI: Responsiveness` row has no reason |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | The 5 files of `main...61fb1cbd` (fix delta `0d268584..61fb1cbd`: script and its test), the real board, the template, and every board row in git history (863 revisions, 1289 unique rows, old and new field split identical) |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Round 2: full suite not run (the caller limited the run to touching tests). 12 Python files that touch the changed files: `2 failed, 349 passed`; the same 2 (`test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, `test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load`) also fail on an export of `main`. `test_manifest_exclusions.sh`: 8 passed, 0 failed |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☑ N/A | Neither companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ pass / ☐ fail / ☐ N/A | New page, no baseline. Screen order now equals board order at 375, 768 and 1280 (Todo, In Progress, Ready for Review, Done, Closed, Blocked). `/tmp/claude-1000/-home-hungnguyenhuu-workspace-pets-personal-agentic-claude/32a8e83b-1f79-4829-a480-98fdbc2b8410/scratchpad/t362r2.Yj0LC5/shots/real-375x812.png`, `real-768x1024.png`, `real-1280x800.png`, `real-1280x800-bottom.png`, `real-375x812-bottom.png`, `long-375.png`, `empty-1280.png`, `watch-375.png`, `docs-375.png` |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ pass / ☐ fail / ☐ N/A | Computed: `--bg #0a0a12`, `--surface #111128`, `--text #e2e2f0`, `--cyan #00d4ff`, `--green #00ff88`, `--amber #ffb800`, `--red #ff3b6b` (the values round 1 matched to the report template); font `"Segoe UI", system-ui, sans-serif`, 16px; cards, chips, nav radius 8px (inline `code` 4px) |
| **UI: Responsiveness at target viewports** | ☑ pass / ☐ fail / ☐ N/A | CDP device metrics on this repo's board: `scrollWidth` equals client width at 375 (375), 768 (753), 1280x800 and 1280x1000 (1265), also with every `details` open; 0 elements outside the viewport; 350 tap targets, minimum 89x44. `/tmp/claude-1000/-home-hungnguyenhuu-workspace-pets-personal-agentic-claude/32a8e83b-1f79-4829-a480-98fdbc2b8410/scratchpad/t362r2.Yj0LC5/shots/real-375x812.png`, `real-768x1024.png`, `real-1280x800.png` |

---

## Stage 4 code review

Reviewer: independent QA reviewer, fresh context. Commit `0d268584edfc82d7621af93a8aab9c4545cc9b16`.

**Verdict: FAIL** (one P1: AC2 board order).

Lane check: `lane: C2, 5 files, 703 lines, EXCEEDS (lines 703 > 500); unpredicted: MANIFEST, tasks/TASK_GUIDE_T362.md` (warn-only).
Entry point `scripts/board_view.py`: present. Stale-reference sweep (README, `site/`): no claim that local mode has no board view. Startup-reads check: N/A, no implementer spawn report in the repo.
Reviewers: correctness, testing, maintainability, standards, adversarial, ux-evaluate, over-engineering. Security review skipped (Risk Low); the untrusted-text check is below. Performance, migration, API: not activated. No fixes applied (the caller forbade changes).

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | pass | Run on this repo's board: rc 0, printed the absolute `--out` path; default path and `--out` covered by tests |
| 2 | **fail** | All 342 board lines parsed (24/4/2/303/7/2), no duplicate ID, none unmatched. On screen the section order differs from the board (P1-1); one clipped-title case (P2-1) |
| 3 | pass | Done and Closed are closed `details` with counts; the other four are open (browser measure) |
| 4 | pass | In-place edit and rename-over save each seen after 2.02 s; survives a missing board and an unwritable output; SIGINT rc 0; browser page reloaded by itself |
| 5 | pass | Only `reports/board.html` written; `--out` as board path, `reports/../` path, absolute path, symlink, hard link and symlink target all refused (rc 2), board unchanged |
| 6 | pass | 20000 random hostile boards: no tag or attribute outside the template set, every `href` matches `#s<n>`; browser made one request (the file) |
| 7 | pass | Missing board: rc 2, one stderr line, nothing created (wording: P3-5) |
| 8 | pass | `MANIFEST` lists the script; `site/docs.html` "Board page" entry visible at 375 and 1280 |

### ux-evaluate

| # | Check | Verdict | Reason |
|---|-------|---------|--------|
| 1 | UX row 1, open work | pass | 375x812: all six counts in view. 1280x1000: counts and four In Progress cards in view (`cli-1280.png`, last card cut at the bottom edge). At 1280x800 only three show; the fourth starts at y=806 (P3-9) |
| 2 | UX row 2, empty board | pass | Open sections show "No tasks" (`empty-375.png`, `empty-1280.png`); Done and Closed hold the same text behind their fold |
| B-a | primary action | pass | Read-only page; section links are in view at both widths |
| B-b | hierarchy, one reading order | **fail** | Nav and DOM order put Blocked after Done and Closed; the screen puts it before them (P1-1) |
| B-c | spacing | pass | One grid, 8px and 16px gaps |
| B-d | touch targets | pass | 350 targets, minimum 89x44. `tap_probe.py` cannot be used: the page's CSP blocks its script, so it was measured through CDP |
| B-e | readable text | pass | 16px body, light text on dark |
| B-f | states | pass | "No tasks"; the note at the top says how to refresh |
| B-g | feedback | pass | `details` opens visibly; a nav link scrolls (it does not open Done) |
| B-h | phone layout | pass | One column, no sideways scroll |
| B-i | one visual language | pass | Cyan for actions, 8px radius on cards and links |

`ux-evaluate: 10 pass, 1 fail, 0 not checked, 0 not checkable. Overall: fail` (2 rows and 9 baseline checks). `site/docs.html` changed entry: no failure found at 375 or 1280.

### P0 — Must Fix

None.

### P1 — Should Fix

| # | File:line | Finding | Failing input | Conf. | Action |
|---|-----------|---------|---------------|-------|--------|
| P1-1 | `scripts/board_view.py:147` | `.folded { order: 1 }` shows Done and Closed after Blocked. AC2 requires board order. `test_ac2_sections_in_board_order_with_each_task_once` reads DOM order only, so it stays green | This repo's board (Todo, In Progress, Ready for Review, Done, Closed, Blocked) shows Blocked 4th. At 375: Blocked y=6443, Done y=6825 | 100 | Remove `order: 1`, or have the owner of the guide change AC2 to allow folded sections last (then make DOM and nav order match). Add a test |

### P2 — Recommended

| # | File:line | Finding | Failing input | Conf. | Action |
|---|-----------|---------|---------------|-------|--------|
| P2-1 | `scripts/board_view.py:92,161-163` | A title is clamped to 4 lines and only an open `details` unclamps it. A row with no extra field has no `details`, so the rest of the title cannot be shown. No such row on the current board | `- [ ] **T900** — ` + "very long title words " x60 + `THE-END \| C1 \| Risk: Low \| P2` at 375 (`long-375.png`) | 100 | Clamp only cards that have `details`, or always add `details` for a long title |
| P2-2 | `scripts/board_view.py:21,115` | In watch mode the 15 s reload closes every open `details`, including Done, even when the board did not change; scroll moved from 3000 to 2784 | `--watch`, open Done and one card's details, wait 15 s: open `details` 2 before, 0 after | 100 | Accept and document as a limit of the no-script design, or choose a longer interval |
| P2-3 | `tests/test_t362_board_view.py:172-176` | `test_ac6_hostile_id_and_heading_stay_text` puts the hostile text in the title; the ID is `T009`. Task ID escaping (`board_view.py:93-94`) has no test. The code escapes it correctly today | Mutation `<span class="id">{task_id}</span>`: `18 passed` | 100 | Add a row `- [ ] **"><img src=x>** — t` |

### P3 — Optional

| # | File:line | Finding | Failing input | Conf. |
|---|-----------|---------|---------------|-------|
| P3-1 | `scripts/board_view.py:24,78` | Rows are dropped with no warning and the count is lower | `- [X] **T4** — upper`, `- [ ] T5 — plain`, `* [ ] **T6** — star`, Blocked table row `\| [T7](tasks/x.md) \| vendor \| them \|` | 100 |
| P3-2 | `scripts/board_view.py:26` | A double-backtick span is split at its `\|`; a stray backtick joins the following fields, so Risk and Priority chips are lost | ``- [ ] **T2** — Use ``a\|b`` here \| C1``; ``- [ ] **T1** — Handle the ` char \| dev \| C2 \| Risk: High \| P0 \| see `x` `` | 100 |
| P3-3 | `scripts/board_view.py:53` | `**` is removed from all text outside code spans, not only bold marks | `guard src/**/secret` renders `guard src//secret` | 100 |
| P3-4 | `scripts/board_view.py:79` | A bold ID in the Blocked table shows its asterisks | `\| **T008** \| vendor \| them \|` | 100 |
| P3-5 | `scripts/board_view.py:228` | A read error says "cannot write the page"; an `--out` error names the random `.tmp` file | no board: `board_view: cannot write the page: No such file or directory: PROJECT_KANBAN.md` | 100 |
| P3-6 | `scripts/board_view.py:218,235` | `--interval` (in no AC; the test uses it) accepts values that crash with a traceback | `--watch --interval nan` (ValueError), `--interval inf` (OverflowError) | 100 |
| P3-7 | `scripts/board_view.py:230-233` | Ctrl-C between the first print and the `try` gives a traceback (narrow window, hit once by a scripted signal) | SIGINT sent as soon as the path line is read | 75 |
| P3-8 | `scripts/board_view.py:111` | An empty "Last updated" value takes the next line | `**Last updated**:` + blank + `## Board` renders `Last updated ## Board.` | 100 |
| P3-9 | guide UX row 1 | At 1280x800 the fourth In Progress card is below the first screen; the row names no height | this repo's board at 1280x800 | 100 |
| P3-10 | `scripts/board_view.py:193` | The page is always mode 0644, whatever the umask or the board's mode | board 0600, umask 077: page `0o644` | 100 |

### Needs validation

None.

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: [not captured by this review: it starts after the implementation commit]

**AFTER**: `python3 scripts/board_view.py --out <shots>/board.html` printed that path, rc 0

**DELTA**: A user in local board mode can read the board as a web page.

**WITNESS**: [reviewer run 2026-11-29; the event trace was not read]

---

## Stage 4 code review, round 2

Reviewer: independent QA reviewer, fresh context. Commit `61fb1cbdaab45efedd2c151165ccbdbf68305702`.

**Verdict: PASS** (no P0 or P1; 2 P2 and the P3 items below stay open).

Lane check: `lane: C2, 5 files, 813 lines, EXCEEDS (lines 813 > 500); unpredicted: MANIFEST, tasks/TASK_GUIDE_T362.md` (warn-only).
Entry point `scripts/board_view.py`: present. Startup-reads check: N/A, no implementer spawn report.
Reviewers: correctness, testing, maintainability, standards, adversarial, ux-evaluate, over-engineering. Security review skipped (Risk Low). Performance covered by adversarial. No fixes applied (the caller forbade changes).

### Round 1 findings

| Round 1 | State | Evidence |
|---------|-------|----------|
| P1-1 order | fixed | Browser section tops follow board order at 375, 768, 1280; test fails when `order: 1` returns |
| P2-1 clipped title | fixed | At 375 a long card with no `details` shows 744 of 744 px; one with `details` shows 96 of 744, then 744 when opened |
| P2-2 reload closes details | accepted | Note is on the page. After 16 s: open `details` 2 then 0, scroll 3000 then 2832. See "Watch note" below |
| P2-3 ID escaping test | fixed | Mutation now: 1 failed |
| P3-1 dropped rows | partly open | `[X]` and linked Blocked row show. `- [ ] T5 — plain` and `* [ ] **T6** — star` are still dropped with no warning |
| P3-2 backticks | fixed for both inputs | The fix adds R2-P2-1 |
| P3-3 `**` removed | mostly fixed | `src/**/secret` stays. `--include=**.py,**.js` still renders `--include=.py,.js` (`board_view.py:30`) |
| P3-4 asterisks in Blocked ID | fixed | `T008` |
| P3-5 error wording | partly open | First write is right. Watch path (`board_view.py:266`) still names the temp file: make `--out` a folder during `--watch`: `not rewritten: Is a directory: .../tmp0r4kr61r.tmp` |
| P3-6 interval | fixed | rc 2, no traceback |
| P3-7 Ctrl-C | fixed | 60 of 60 rc 0 |
| P3-8 Last updated | partly open | Empty value is right. `**Last updated**: ` with one trailing space renders `Last updated . ` (`board_view.py:123`) |
| P3-9 UX row height | open | At 1280x800 three of four In Progress cards show; `T385` starts at y=807 |
| P3-10 page mode | fixed | 0600, 0640, 0664, 0444 follow the board, also in watch mode |

### New findings

#### P0 — Must Fix

None.

#### P1 — Should Fix

None.

#### P2 — Recommended

| # | File:line | Finding | Failing input | Conf. | Action |
|---|-----------|---------|---------------|-------|--------|
| R2-P2-1 | `scripts/board_view.py:39-40` | Regression in the fix: with an odd count, every `\|` splits, also inside a closed code span. A backslash at the end of a code span makes the count odd although the Markdown is valid. Round 1 code read both inputs correctly. Breaks the guide's edge case "`\|` inside a backtick span ... does not split a field". No row on the current board or in git history triggers it | ``- [ ] **T1** — Strip the trailing `\` then run `ps aux \| grep x` \| dev \| C1`` gives title ``Strip the trailing `\` then run `ps aux``. Also ``Run `ps aux \| grep x`, don`t stop \| C1`` | 100 | Do not drop the closing backtick of `` `\` `` from the count; for a stray backtick, consider splitting only after the last closed span. Add both inputs as tests |
| R2-P2-2 | `tests/test_t362_board_view.py:291` | The stray-backtick test passes without the fallback, because `Risk: High` then sits in the title, which is also before `<details>` | Mutation `if False:` at `board_view.py:39`: `28 passed` | 100 | Assert the chip markup, for example `>Risk: High</span>` |

#### P3 — Optional

| # | File:line | Finding | Failing input | Conf. |
|---|-----------|---------|---------------|-------|
| R2-P3-1 | `scripts/board_view.py:30,64` | New bold rule is quadratic on openers with no closer | `"**a " * 8000` in one field: 5.5 s (round 1 code 0.001 s); 2000 openers 0.36 s. Real board renders in 0.075 s | 100 |
| R2-P3-2 | `scripts/board_view.py:85-91` | Blocked table: a linked ID shows raw Markdown; a second table's header and a `—` placeholder row count as tasks (the last two predate the fix) | `\| [T7](tasks/x.md) \| v \| t \|` shows `[T7](tasks/x.md)`; `\| — \| — \| — \|` shows task `—` | 100 |
| R2-P3-3 | `scripts/board_view.py:125` | The watch note does not say that Done and Closed fold again, or how to read without reload | `--watch`, open Done, scroll down, wait 15 s | 100 |

#### Needs validation

None.

### Watch note

The note is enough for this task (Risk Low, P3). It is true, it shows in the first screen at 375px, and AC6 (no script) rules out keeping the open state in the page. Its limits: it is not visible after scrolling, "opened details" does not name the Done and Closed folds, and it does not say "run without `--watch` to read at length" (R2-P3-3).

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | pass | Real board: rc 0, absolute path printed |
| 2 | pass | 342 rows, same split as round 1 code; board order on screen. Rare input in R2-P2-1 |
| 3 | pass | Done and Closed folded with counts; other sections open |
| 4 | pass | In-place edit, rename save, missing board, unwritable output then recovery all seen; SIGINT rc 0 |
| 5 | pass | Board guard: 5 path forms refused, board unchanged |
| 6 | pass | Fuzz clean; browser requested only the page file |
| 7 | pass | rc 2, `board_view: cannot read PROJECT_KANBAN.md: No such file or directory; run this in the project root`, no file |
| 8 | pass | `MANIFEST` unchanged by the fix; "Board page" entry visible at 375 and 1280 |

### ux-evaluate

Row 1 (open work): pass at 375 (all six counts end at y=316) and 1280x1000 (four In Progress cards start in view, the last cut at the bottom edge); round 1 P3-9 at 800px high. Row 2 (empty board): pass. Baseline B-a to B-i: pass; B-b (one reading order) failed in round 1 and passes now.
`ux-evaluate: 11 pass, 0 fail, 0 not checked, 0 not checkable. Overall: pass`
