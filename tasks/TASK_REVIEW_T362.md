# TASK_REVIEW — T362: Local-mode live board view

> Sibling of `tasks/TASK_GUIDE_T362.md`. Everything here is **filled by the reviewer at Stage
> 4/5** — it is deliberately NOT in the guide, because the implementing agent re-reads the guide on
> every turn and never fills these two sections.
>
> Consumers resolve each section **guide first, this file second** (`.claude/hooks/lib/guide_sections.py`):
> a legacy guide that still carries these sections inline keeps working unchanged, and a stray
> review file can never override an inline section.

---

## Evidence

Screenshot directory (called `<shots>` below):
`/tmp/claude-1000/-home-hungnguyenhuu-workspace-pets-personal-agentic-claude/32a8e83b-1f79-4829-a480-98fdbc2b8410/scratchpad/t362rev.toMjho`

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | `tests/test_t362_board_view.py`, 18 tests. Gaps: P1-1 (visual order) and P2-3 (task ID escaping) |
| Verification command run | ☑ pass / ☐ fail | `python3 -m pytest -q -p no:cacheprovider tests/test_t362_board_view.py` printed `18 passed in 2.95s` (commit `0d268584`) |
| Negative cases hold | ☑ pass / ☐ fail | Mutations on a temp copy of `scripts/board_view.py` (each replacement asserted present): 13 of 15 turned the suite red (title not escaped: 3 failed; no board guard, no samefile, code span splits, Done not folded, no CSP, refresh always, no refresh in watch, watch never rewrites, Blocked table dropped, no empty text, chips off: 1 failed each; no OSError catch: 2 failed). 2 survived with `18 passed`: "id not escaped" (P2-3) and "watch no skip missing" (the OSError catch covers that case, so behaviour is the same) |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | Reviewed: the 5 files of `main...0d268584`, plus the board formats (`PROJECT_KANBAN.md`, template, `.claude/hooks/lib/board/render.py`) and tests that mention `MANIFEST` or `site/docs.html`. No direct callers (new script) |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Full suite not run (the caller limited the run to touching tests). Python: 948 passed, 2 failed in two runs (511+2, then 437). Both failures (`test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, `test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load`) fail with the same messages on an export of `main`. Node (3 files): 66 pass, 1 fail, same totals on the `main` export. Shell: `test_manifest_exclusions.sh` 8/0, `test_harness_fetch.sh` 9/0, `test_install_update_smoke.sh` 9/0. Other shell tests that mention these files were not run |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☑ N/A | Neither companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☑ fail / ☐ N/A | New page, no baseline. On screen the order is Todo, In Progress, Ready for Review, Blocked, Done, Closed at 375, 768 and 1280; the board and the nav say Done, Closed, Blocked (AC2, P1-1). `<shots>/real-375-blocked.png`, `<shots>/real-1280.png`. `site/docs.html` entry reads well: `<shots>/docs-branch-375.png`, `<shots>/docs-branch-1280.png` |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ pass / ☐ fail / ☐ N/A | `--bg --surface --text --cyan --green --amber --red` equal `templates/report_template.html` `:root`; computed font `"Segoe UI", system-ui, sans-serif`, 16px; cards, chips and nav radius 8px (inline `code` 4px) |
| **UI: Responsiveness at target viewports** | ☑ pass / ☐ fail / ☐ N/A | CDP device metrics on this repo's board: `scrollWidth` equals client width at 375 (375), 768 (753) and 1280 (1265), also with every `details` open; no element outside the viewport; 350 tap targets at 375, minimum 89x44. `<shots>/real-375.png`, `real-768.png`, `real-1280.png` |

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
