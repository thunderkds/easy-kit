# TASK_REVIEW — T394: `board_view.py` cases left open by the T362 review

---

## Auto decisions

Mode: auto
1. Code and tests were written before this task guide, against Hard-Stop Gate 1; the guide was written next, before any review — RULE: `AGENTS.md` § Permanent Rules ⚠ decided for you — please review
2. R2-P3-3 (watch note wording) and P3-9 (card height) stay open: the board row does not name them — RULE: `tasks/TASK_GUIDE_T394.md` § Requirement
3. Round 1 findings are all fixed on the branch, then reviewed again — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4
4. Sensitive-path hook, not asked under `[admin]`: some Bash calls named a dotenv file only as test text; no such file was read or written — RULE: `docs/claude-md/tracks.md` § Admin tag
5. Only the apostrophe of `n't` is set aside; every other stray backtick splits a closed span, as `main` does: three wider guesses each hid fields that `main` showed (review rounds 1 to 3) — SAFER OPTION: never lose a field the old script showed ⚠ decided for you — please review
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_t394_board_view_cases.py tests/test_t362_board_view.py` — `93 passed`; reviews — `Reviewer: T394` rounds 1-3 FAIL (`8effe876`, `812d2506`, `1f3987b3`), round 4 PASS at `cbc7c21a` (4 P3 open); `code-review` Skill by the Supervisor at `8effe876`; real run — old and new script render the main checkout's board the same, and one stray backtick typed at 25,446 points of its rows loses no field the old script showed; full suite not run (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A guess about what the writer meant can hide what a strict reader showed (T394, 2026-11-29)"
Paused: parked — /verify (hand run) 2026-11-30 on `f1e05c27`: FAIL, AC 4 with a glob and a bold pair in one field — needs: the owner's choice (fix round, or accept as a P3 and verify again)
Not done: merge (admin: after the auto verify pass); auto verify: ☐ blocked (session 4d74a640-1310-44c2-9260-ff6af8cc518a, commit fc2c8e627eff046bd202ab5b1e7bd0a1d2c55037, log .claude/verify-runs/T394-fc2c8e627eff.log)

---
Closed: row moved to Done 2026-11-29 — auto verify pass (session 0227ceff-a268-44ff-a997-ba61652b3069, commit 868c8c209a0b94d7a0f464d236bc4c9df8bd5098); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t394_board_view_cases.py`, `tests/test_t362_board_view.py`: `45 passed in 7.51s`. Reviewer round 1 at `8effe876`: `45 passed in 6.59s`; gaps in R1-P2-3 and R1-P3-1. Reviewer round 2 at `812d2506`: `75 passed in 3.54s`; gap in R2-P1-1. Reviewer round 3 at `1f3987b3`: `82 passed in 3.77s`; gaps in R3-P1-1, R3-P1-2 and R3-P3-3. Reviewer round 4 at `cbc7c21a`: `93 passed in 4.21s`; the parity half of the new condition has no test (R4-P3-3) |
| Verification command run | ☑ pass | `45 passed in 7.51s`. Reviewer round 1 at `8effe876`: `45 passed in 6.59s`. Reviewer round 2 at `812d2506`: `75 passed in 3.54s`. Reviewer round 3 at `1f3987b3`: `82 passed in 3.77s`. Reviewer round 4 at `cbc7c21a`: `93 passed in 4.21s` |
| Negative cases hold | ☑ pass / ☐ fail | Reviewer round 1: R1-P1-1 (Blocked rows dropped), R1-P1-2 (bold marks kept), R1-P2-1, R1-P2-2. BEFORE reproduced (new tests, old script): `13 failed, 32 passed in 24.14s`. Reviewer round 2 at `812d2506`: round 1 inputs now hold; R2-P1-1 fails (a stray backtick before a `(`x`)` span drops the chips that `main` shows). Reviewer round 3 at `1f3987b3`: the round 2 P1 and P2 inputs now hold; R3-P1-1 fails (a `` `- ` `` span plus one stray backtick: `main` shows 3 chips, branch 0, command-line run) and R3-P1-2 fails (20,000 `(**a ` openers: 40.5 s, AC 5 limit 5 s). Reviewer round 4 at `cbc7c21a`: the round 3 P1 inputs now hold on the command line (same chips and title as `main`; 20,000 openers of each tested shape in 0.05 to 0.19 s). One backtick at every insert point of 1,372 historical rows: `lost 0 of 1226470` field boundaries that `main` showed. Mutations: fallback off `7 failed, 86 passed`; apostrophe, glob, dash-row and later-header rules off `1 failed, 92 passed` each. Rare shapes stay open as P3 (R4-P3-1, R4-P3-2) |
| verify | ☒ fail | /verify run by the brain at the owner's request (hand run, not the hook), session 7e4786d1-97b6-42d7-90da-33880ed6856b, commit f1e05c277fa8199f5d1680dae2bb5adb193e39b8 — fail: AC 4 does not hold when a glob and a bold pair share one field (see `## /verify (hand run), 2026-11-30`) |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | The 5 files of `main...8effe876`, the board template, the two current boards and 876 board revisions in git history. Round 2: `main...812d2506`, the round 1 inputs, the current boards and 887 boards from history files. Round 3: `main...1f3987b3`, the round 2 inputs, the two current boards, 894 boards from history files and one-stray / two-stray insert runs on their rows. Round 4: `main...cbc7c21a`, the round 3 inputs, the two current boards, 895 historical board versions plus the two current boards, and backtick insert runs on their rows |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Reviewer round 1: full suite not run (run limited to touched tests). The two task files: `45 passed`; `tests/test_companion_doctrine.py tests/test_board_triage.py` (they read every task guide): `33 passed in 1.56s`. Reviewer round 2: full suite not run (run limited to touched tests). The two task files: `75 passed`; the same two guide-reading files: `33 passed in 0.89s`. Reviewer round 3: full suite not run (run limited to touched tests). The two task files: `82 passed in 3.77s`; the same two guide-reading files: `33 passed in 0.86s`. Reviewer round 4: full suite not run (run limited to touched tests). The two task files: `93 passed in 4.21s`; the same two guide-reading files: `33 passed in 0.81s` |
| **Companion score (easy-verifier)** | ☑ N/A | no companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No CSS or markup structure changed. Old and new script on the current board: 350 `<article` pieces each, 0 differ. Round 2 at `812d2506`: old and new pages equal on the main checkout board (349 `<article`) and the worktree board (346). Round 3 at `1f3987b3`: old and new pages equal on the same two boards (349 and 346 `<article`). Round 4 at `cbc7c21a`: old and new pages equal on the same two boards (349 and 346 `<article`) |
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

---

## Review: round 2

Reviewer: independent QA reviewer, fresh context. Commit `812d25064fff8ffb0f481f9c90f772cdfed47287`, diff `main...812d2506`. Baseline: `git show main:scripts/board_view.py`.

**Verdict: FAIL** (1 P1, 1 P2, 2 P3).

Tests: the two task files `75 passed in 3.54s`; `tests/test_companion_doctrine.py tests/test_board_triage.py` `33 passed in 0.89s`. Full suite not run. Security review skipped (Risk Low). No code fix applied.

### Round 1 findings on this commit

| Finding | Status | Run evidence |
|---------|--------|--------------|
| R1-P1-1 Blocked rows dropped | fixed (narrow rest: R2-P3-1) | Indented row, blank after separator, comment, blank between rows, no leading pipe, dash row: same IDs as `main` |
| R1-P1-2 bold marks kept | fixed (narrow rest: R2-P3-2) | The six inputs render the same text as `main` |
| R1-P2-1 triple backticks | fixed | ``Use ```a \| b``` here``: one title, `<code>a \| b</code>`, field `C1` |
| R1-P2-2 false tasks | fixed | The six lines give no task, as on `main` |
| R1-P2-3 fallback untested | test added and bites; the new condition causes R2-P1-1 | `if False:` in place of the condition fails `test_spans_that_cannot_be_told_apart_split_at_every_pipe` |
| R1-P3-1 bare-ID guard untested | fixed | Guard removed: the six `looks_like_an_id` cases fail |
| R1-P3-2 `LINK` | fixed | 40000 `[`: 0.001 s; `[T7](http://x/a_(b))` shows `T7` |
| R1-P3-3 watch test could hang | fixed | Message removed from the script: the test fails after 20.10 s with `no message about the failed write` |

(In the mutation runs the copies had no `MANIFEST`, so `test_ac8_manifest_and_docs_name_the_script` also failed there; it is not counted.)

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | the tested shapes pass; the change brings a regression | R2-P1-1 |
| 2 | pass | Stray holding removed: `test_ac2_backticks_double_and_unpaired` fails |
| 3 | pass | Row-shape and negative cases in the 75 |
| 4 | pass (see R2-P3-2) | `--include=**.py,**.js,**.ts` keeps its stars; bold marks dropped |
| 5 | pass | 20000 openers: `main` 12.735 s, branch 0.005 s |
| 6 | pass (see R2-P3-1) | Linked ID, dash rows, second header |
| 7 | pass | Watch test in the 75; watch code unchanged since round 1 |
| 8 | pass | Pages equal on both current boards; `parse` equal on 887 boards. Pages differ on some old boards only in the T066 and T079 cards, where code spans and bold marks now read correctly |

### P0 — Must Fix

None.

### P1 — Should Fix

| # | File:line | Finding | Failing input | Conf. | Action |
|---|-----------|---------|---------------|-------|--------|
| R2-P1-1 | `scripts/board_view.py:50-54,71` | Regression against `main` and against `8effe876` (added by `f817249c`). `spans_look_right` trusts the pairing unless a span body ends in a space. A stray backtick before a span that opens right after a non-space then pairs with that opener, and every `\|` between them is lost | ``- [ ] **T1** — Quote the `name field \| backend \| C2 \| Risk: High \| P0 \| see (`scripts/board_view.py`)`` (command-line run). `main`: title ``Quote the `name field``, chips `C2`, `Risk: High`, `P0`, two detail items. Branch: no chip, no detail, the whole row in the title. Same with ``**`x`**``, ``path:`x` ``, ``"`x`"`` and the stray ``(`)``. Blocked row ``\| T7 \| the `name field \| see (`x`) \|``: `main` two cells, branch one. On the main checkout board, one typed stray lost fields at 36 of 2845 insert points; 185 of its 1790 code spans open right after a non-space | 100 | Do not infer correct pairing from the trailing space alone. Either go back to `if not clear:` (the `8effe876` condition gives the `main` fields on this input; the ``the tick` mark`` after-a-span shape then splits as on `main`, so state that limit and drop its test), or also use the fallback when a span body holds a whole chip field (suggestion, not run). Add the failing input as a test |

### P2 — Recommended

| # | File:line | Finding | Failing input | Conf. | Action |
|---|-----------|---------|---------------|-------|--------|
| R2-P2-1 | `scripts/board_view.py:42,61-62` | Regression against `main`, also in `8effe876` (missed in round 1): `STRAY` holds the real closer of `` `id`s ``. With one more stray the count turns even, the text counts as clear, and the pipes are lost | ``Rename the `id`s \| C2 \| Risk: High \| P0 \| a 5` disk``: `main` five fields, branch one | 100 | Hold a letter-letter backtick only when it has no opener to close, or check the pairing after holding; add the test |

### P3 — Optional

| # | File:line | Finding | Failing input | Conf. |
|---|-----------|---------|---------------|-------|
| R2-P3-1 | `scripts/board_view.py:129-132` | A Blocked data row that starts a block and sits right above a dash-only or empty row is read as a header and dropped; `main` shows it | After header, rule, `\| T1 \| a \|`: blank line, `\| T2 \| b \|`, `\| - \| - \|` (or an empty `\|`-row): `main` `T1, T2`, branch `T1` | 100 |
| R2-P3-2 | `scripts/board_view.py:35-36` | A bold text that holds an unquoted `**word` now loses the wrong pair | `**Fix (**kwargs) handling**`: `main` `Fix (**kwargs) handling`, branch `**Fix (kwargs) handling`; same shape with `**Match **.py files** now` | 100 |

### Needs validation

None.

---

## Review: round 3

Reviewer: independent QA reviewer, fresh context. Commit `1f3987b3f3f9c581371043230b7734dbef4a734d`, diff `main...1f3987b3`. Baseline: `git show main:scripts/board_view.py`.

**Verdict: FAIL** (2 P1, 0 P2, 4 P3).

Tests: the two task files `82 passed in 3.77s`; `tests/test_companion_doctrine.py tests/test_board_triage.py` `33 passed in 0.86s`. Full suite not run. Security review skipped (Risk Low). No code fix applied.

### Round 2 findings on this commit

| Finding | Status | Run evidence |
|---------|--------|--------------|
| R2-P1-1 stray before a later span | listed inputs fixed; fields are still lost in another shape (R3-P1-1) | `(`x`)`, `**`x`**`, `path:`x``, `"`x`"` and the Blocked row: same fields as `main`; the `(`)` input: same as `main` |
| R2-P2-1 `` `id`s `` | fixed | Same five fields as `main` |
| R2-P3-1 data row above a placeholder row | fixed | `\| - \| - \|` and an empty row: `T1, T2, T3`, as on `main`. A `--` or `---` rule right below still makes the row a header, which is what Markdown means (not a finding). Side effect: R3-P3-1 |
| R2-P3-2 bold and `**word` | half fixed | The first input matches `main`; the second is still open (R3-P3-2) |

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | **fail** | The named shapes pass in the 82. "Any other stray backtick splits as before" does not hold (R3-P1-1, R3-P3-4) |
| 2 | pass | Stray holding and fallback both removed in a scratch copy: `test_ac2_backticks_double_and_unpaired` fails (`1 failed`). Holding removed alone: 2 cases of `test_a_pipe_inside_a_closed_code_span_does_not_split` fail |
| 3 | pass | Row-shape and negative cases in the 82; row code unchanged since round 2 |
| 4 | pass (see R3-P3-2) | Glob and bold cases in the 82 |
| 5 | **fail** | R3-P1-2 |
| 6 | pass for `---` and `--` rules (see R3-P3-1) | Linked ID, dash rows, second header |
| 7 | pass | Watch test in the 82; watch code unchanged since round 2 |
| 8 | pass | `render` of old and new script equal on both current boards (349 and 346 `<article`); `parse` equal on 894 boards |

(The mutation copies had no `MANIFEST`, so `test_ac8_manifest_and_docs_name_the_script` also failed there; it is not counted.)

### P0 — Must Fix

None.

### P1 — Should Fix

| # | File:line | Finding | Failing input | Conf. | Action |
|---|-----------|---------|---------------|-------|--------|
| R3-P1-1 | `scripts/board_view.py:38,50-57` | Regression against `main`, breaks AC1 (also on `812d2506`; missed in rounds 1 and 2). `STRAY` takes the closing backtick of a code span that ends in a space for a lone stray. When one real stray is elsewhere in the row, that closer is set aside, the opener pairs with the stray, the text counts as clear, and every `\|` between them is lost. A span that starts with a space (`` ` --watch` ``) fails the same way | Command-line run: ``- [ ] **T1** — Rows start with `- ` here \| C2 \| Risk: High \| P0 \| a 5` disk``. `main`: chips `C2`, `Risk: High`, `P0`, title ``Rows start with <code>- </code> here``, one detail. Branch: no chip, no detail, the whole row in the title. Blocked row ``\| T7 \| rows start with `- ` here \| a 5` disk \|``: `main` two cells, branch one. The stray before the span fails too. Board history holds 3 row texts with such a span (`` `- ` ``, `` `^## ` ``): one stray inserted in them gives fewer fields than `main` at 9654 of 13299 points; 0 of 137292 points in 250 other rows | 100 | Do not set aside a backtick that can be the closer of such a span, or drop the "alone between spaces" shape (that changes AC1, so the Supervisor decides). Add the input above, with the stray before and after the span (suggestion, not run) |
| R3-P1-2 | `scripts/board_view.py:36` | Breaks AC5, slower than `main`, new in `1f3987b3`. A pair now stops only at an opener after a space, so openers after `(`, `"` or `.` are each scanned to the end of the field (quadratic) | `(**a ` × 20000 in a title: command-line run 40.5 s (`inline` alone: branch 40.7 s, `main` 18.8 s, `812d2506` 0.005 s). `.**a `: 42.0 s. `"**a `: 84.2 s. The input is the stress size that AC5 itself names; no board in history is near it | 100 | The `812d2506` pattern `(?!OPENER).` is fast but brings back R2-P3-2 (a P3). Keep that, or find a stop rule that covers punctuation. Add `(**a ` × 20000 to the AC5 test (suggestion, not run) |

### P2 — Recommended

None.

### P3 — Optional

| # | File:line | Finding | Failing input | Conf. |
|---|-----------|---------|---------------|-------|
| R3-P3-1 | `scripts/board_view.py:124` | AC6 partly: a second table whose rule has single dashes shows its header as a task. `main` does the same; `812d2506` did not | Second table with rule `\| - \| - \|`, `\|:-:\|:-:\|` or `\|:-\|:-\|`: a card `Task` | 100 |
| R3-P3-2 | `scripts/board_view.py:35-36` | Rest of R2-P3-2: the wrong pair is dropped | `**Match **.py files** now`: `main` `Match **.py files now`, branch `**Match .py files now`. `**Pass **kwargs through** here`: `main` `Pass **kwargs through here`, branch `**Pass kwargs through here` | 100 |
| R3-P3-3 | `scripts/board_view.py:64` | The new odd-count half of the fallback condition has no test | `if not clear:` in place of the condition: no behaviour test fails | 100 |
| R3-P3-4 | `scripts/board_view.py:31,63-71` | AC1, rare shapes that keep fewer fields than `main`: one stray plus a later escaped `` \` ``; two typed strays (even count) | ``Quote the `name field \| C2 \| Risk: High \| P0 \| the \` char``: `main` 5 fields, branch 1 (Markdown also reads this as one span). ``…into `docs/claude-md/*.md``` with short pointers \| C2 \| Done …: `CLAUDE.md` …``: `main` 3, branch 1. Random two-stray inserts on real rows: real field boundaries lost against `main` in 364 of 150000. One stray in the 10 rows that hold `` \` ``: 0 of 7772 | 100 |

### Needs validation

None.

---

## Review: round 4

Reviewer: independent QA reviewer, fresh context. Commit `cbc7c21ad85cb64becd31907235fbb2bfafceaa1`, diff `main...cbc7c21a`. Baseline: `git show main:scripts/board_view.py`.

**Verdict: PASS** (0 P0, 0 P1, 0 P2, 4 P3).

Tests: the two task files `93 passed in 4.21s`; `tests/test_companion_doctrine.py tests/test_board_triage.py` `33 passed in 0.81s`. Full suite not run. Security review skipped (Risk Low). No code fix applied. Lane check (warn-only): `lane: C1, 4 files, 453 lines, EXCEEDS (lines 453 > 250); unpredicted: tasks/TASK_GUIDE_T394.md`.

### Round 3 findings on this commit

| Finding | Status | Run evidence |
|---------|--------|--------------|
| R3-P1-1 span that ends in a space | fixed | `` `- ` `` with the stray after and before, `` `^## ` `` and the Blocked row: same chips, title and details as `main` (command-line run) |
| R3-P1-2 openers after punctuation | fixed | 20,000 openers, command-line run: `(**a ` 0.054 s, `"**a ` 0.055 s, `.**a ` 0.054 s, `**a ` 0.046 s |
| R3-P3-1 single-dash rule in a second table | open, same as `main` | R4-P3-2 |
| R3-P3-2 wrong bold pair | fixed | Both inputs render the same title as `main`. 500,000 random strings: `drop_bold` equals the old pattern everywhere outside the `,**.x` shape |
| R3-P3-3 untested half of the condition | moved, still untested | R4-P3-3 |
| R3-P3-4 rare shapes that keep fewer fields | open | R4-P3-1 |

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | pass (see R4-P3-1) | Named shapes in the 93. One backtick at every insert point of 1,372 historical rows: `lost 0 of 1226470` boundaries that `main` showed. Random rows of single-tick fragments with one or two strays and no `\``: 0 of 400,000 with fewer fields than `main` |
| 2 | pass | Fallback off: `7 failed, 86 passed`, `test_ac2_backticks_double_and_unpaired` among them |
| 3 | pass (see R4-P3-4) | Row-shape and negative cases in the 93 and on the command line |
| 4 | pass | Glob and bold cases in the 93; glob rule off: `1 failed, 92 passed` |
| 5 | pass | Twelve opener and backtick shapes, 20,000 repeats each, command-line run: at most 0.19 s |
| 6 | pass (see R4-P3-2) | Linked ID, dash rows, second header with `---` and `:---:` rules |
| 7 | pass | Watch test in the 93; blank and tab-only `Last updated` show no note on the command line |
| 8 | pass | `render` of old and new script equal on both current boards (349 and 346 `<article`). 897 boards: `parse differs 0`; the rendered cards of one task ID differ; in the sampled card the branch now reads the code span correctly |

(Boards: 895 historical versions from `git cat-file --batch` plus the two current ones.)

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

None.

### P3 — Optional

| # | File:line | Finding | Failing input (fields on `main` to branch) | Conf. |
|---|-----------|---------|---------------------------------------------|-------|
| R4-P3-1 | `scripts/board_view.py:31,52-55` | AC1, contrived shapes that keep fewer fields than `main`; each needs two or more typing slips, or one slip plus an escaped `\``. One stray plus a later `\``; two extra backticks next to an existing one; an `n`t` slip plus two more strays | ``Quote the `name field \| C2 \| Risk: High \| P0 \| the \` char``: 5 to 1. ``isn`t it \| an \` escaped``: 2 to 1. ``Split into ```docs/*.md` \| C2 \| Done: `CLAUDE.md` now``: 3 to 1 (two adjacent extra ticks: 22804 of 1226470 insert points, none away from a tick). ``don`t use the ` char \| C2 \| Risk: High \| P0 \| a 5` disk``: 5 to 1 | 100 |
| R4-P3-2 | `scripts/board_view.py:149-151` | AC6, a second table whose rule has only single dashes shows its header as a task, as on `main` | Second table with rule `\| - \| - \|`: a card `Task` | 100 |
| R4-P3-3 | `scripts/board_view.py:52` | The even-count half of the condition has no test | `len(...) % 2 == 0 or` removed: `93 passed` | 100 |
| R4-P3-4 | `scripts/board_view.py:28` | AC3, a bare ID before a two-hyphen dash is not shown, as on `main` | `- [x] T5 -- two`: no card | 100 |

### Needs validation

None.

---

## /verify (hand run), 2026-11-30

Run by the brain at the owner's request, session 7e4786d1-97b6-42d7-90da-33880ed6856b, commit `f1e05c277fa8199f5d1680dae2bb5adb193e39b8`. Branch `fix/t394-board-view-cases`, 9 commits over `main`. Since `868c8c20` (the earlier pass) only `memory/learnings.md` and this file changed; `scripts/board_view.py` is the same.

**Verdict: FAIL** (AC 4, one input shape; better than `main`, not as the criterion says).

Method: cold start, CLI surface. `python3 scripts/board_view.py --out <page>` on crafted boards in a scratch folder, and on this worktree's `PROJECT_KANBAN.md`; `main:scripts/board_view.py` run on the same input for comparison. No tests run.

| AC | Input | Result |
|----|-------|--------|
| 1 | `` `a\|b\` then `x|y` `` (span ends in a backslash) | ✅ title `odd ticks <code>a\|b\</code> then <code>x|y</code>`, chips kept |
| 1 | ``don`t split `x|y` here`` | ✅ `<code>x|y</code>`, no split |
| 1 | another stray tick: ``stray ` tick `x|y` `` | ✅ splits, as `main` does |
| 3 | `* [ ]` bullet, `- [ ] T005 — …`, `- [ ] ABC-12 \| …` | ✅ three cards |
| 3 | `- [ ] UTF-8 handling` | ✅ no card |
| 4 | `**.py,**.js` alone; `**bold** then globs **.py,**.js`; `guard **.py and **.md`; `**Done.** keep src/**/x` | ✅ as written, bold dropped |
| 4 | `globs **.py,**.js and **bold** text` | ❌ branch: `globs .py,**.js and **bold text`; `main`: `globs .py,.js and bold text`. The first glob loses its stars and the bold pair keeps one mark |
| 5 | 20,000 `**x ` openers in one field | ✅ whole run 0.05 s |
| 6 | `[T008](tasks/x.md)`, `\| — \|`, `\| - \|`, a second table's header | ✅ cards `T008` and `T009` only |
| 7 | blank `**Last updated**:` | ✅ no note |
| 7 | `--watch --out ro/page.html` in a read-only folder | ✅ `board_view: cannot write ro/page.html: Permission denied`, exit 2 |
| 8 | this worktree's `PROJECT_KANBAN.md`, branch vs `main` | ✅ 346 cards each, all identical |

Finding V-1 (AC 4): `OPENER` (`scripts/board_view.py:36`) takes the `**` of `**.py` as a bold opener when a later `**` in the field can close it, so in `**.py,**.js and **bold**` the first glob pairs with the bold opener. The tests cover a glob alone and bold alone, never both in one field (`tests/test_t394_board_view_cases.py:55-63`).
