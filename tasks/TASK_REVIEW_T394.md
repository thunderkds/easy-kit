# TASK_REVIEW — T394: `board_view.py` cases left open by the T362 review

---

## Auto decisions

Mode: auto
1. Code and tests were written before this task guide, against Hard-Stop Gate 1; the guide was written next, before any review — RULE: `AGENTS.md` § Permanent Rules ⚠ decided for you — please review
2. R2-P3-3 (watch note wording) and P3-9 (card height) stay open: the board row does not name them — RULE: `tasks/TASK_GUIDE_T394.md` § Requirement
3. Round 1 findings are all fixed on the branch, then reviewed again — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4
4. Sensitive-path hook, not asked under `[admin]`: some Bash calls named a dotenv file only as test text; no such file was read or written — RULE: `docs/claude-md/tracks.md` § Admin tag
5. Only the apostrophe of `n't` is set aside; every other stray backtick splits a closed span, as `main` does: three wider guesses each hid fields that `main` showed (review rounds 1 to 3) — SAFER OPTION: never lose a field the old script showed ⚠ decided for you — please review
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_t394_board_view_cases.py tests/test_t362_board_view.py` — `106 passed` at `109bf507` (2026-11-30; `93 passed` at round 4); reviews — `Reviewer: T394` rounds 1-3 FAIL (`8effe876`, `812d2506`, `1f3987b3`), round 4 PASS at `cbc7c21a` (4 P3 open), rounds 5-8 PASS at `3380e058`, `b0e19bd4`, `f0cd33cc`, `109bf507` (P3 only); `code-review` Skill by the Supervisor at `8effe876`; real run — old and new script render the main checkout's board the same, and one stray backtick typed at 25,446 points of its rows loses no field the old script showed; full suite not run (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A guess about what the writer meant can hide what a strict reader showed (T394, 2026-11-29)"
Paused: parked — fix round 2026-11-30 done: /verify (hand run) PASS at `109bf507`, Reviewer: T394 round 8 PASS at `109bf507` — needs: the owner's merge decision; this verify row is a hand run by the brain, not a hook-written row and not a `/verify by the user` row, so the merge gate may not count it
Not done: merge (admin: after the auto verify pass); auto verify: ☐ blocked (session 4d74a640-1310-44c2-9260-ff6af8cc518a, commit fc2c8e627eff046bd202ab5b1e7bd0a1d2c55037, log .claude/verify-runs/T394-fc2c8e627eff.log)

---
Closed: row moved to Done 2026-11-29 — auto verify pass (session 0227ceff-a268-44ff-a997-ba61652b3069, commit 868c8c209a0b94d7a0f464d236bc4c9df8bd5098); Gates 5 and 6 checked
Resolved 2026-11-30 (session 7e4786d1-97b6-42d7-90da-33880ed6856b): the stop-hook line that stood here ("no test run in memory/event-trace/T394.jsonl"; "no `code-review` Skill call") — the task tests ran under T394 and `code-review` was called four times in this session; see `## Fix round after the hand /verify, 2026-11-30`

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t394_board_view_cases.py`, `tests/test_t362_board_view.py`: `45 passed in 7.51s`. Reviewer round 1 at `8effe876`: `45 passed in 6.59s`; gaps in R1-P2-3 and R1-P3-1. Reviewer round 2 at `812d2506`: `75 passed in 3.54s`; gap in R2-P1-1. Reviewer round 3 at `1f3987b3`: `82 passed in 3.77s`; gaps in R3-P1-1, R3-P1-2 and R3-P3-3. Reviewer round 4 at `cbc7c21a`: `93 passed in 4.21s`; the parity half of the new condition has no test (R4-P3-3) |
| Verification command run | ☑ pass | `45 passed in 7.51s`. Reviewer round 1 at `8effe876`: `45 passed in 6.59s`. Reviewer round 2 at `812d2506`: `75 passed in 3.54s`. Reviewer round 3 at `1f3987b3`: `82 passed in 3.77s`. Reviewer round 4 at `cbc7c21a`: `93 passed in 4.21s` |
| Negative cases hold | ☑ pass / ☐ fail | Reviewer round 1: R1-P1-1 (Blocked rows dropped), R1-P1-2 (bold marks kept), R1-P2-1, R1-P2-2. BEFORE reproduced (new tests, old script): `13 failed, 32 passed in 24.14s`. Reviewer round 2 at `812d2506`: round 1 inputs now hold; R2-P1-1 fails (a stray backtick before a `(`x`)` span drops the chips that `main` shows). Reviewer round 3 at `1f3987b3`: the round 2 P1 and P2 inputs now hold; R3-P1-1 fails (a `` `- ` `` span plus one stray backtick: `main` shows 3 chips, branch 0, command-line run) and R3-P1-2 fails (20,000 `(**a ` openers: 40.5 s, AC 5 limit 5 s). Reviewer round 4 at `cbc7c21a`: the round 3 P1 inputs now hold on the command line (same chips and title as `main`; 20,000 openers of each tested shape in 0.05 to 0.19 s). One backtick at every insert point of 1,372 historical rows: `lost 0 of 1226470` field boundaries that `main` showed. Mutations: fallback off `7 failed, 86 passed`; apostrophe, glob, dash-row and later-header rules off `1 failed, 92 passed` each. Rare shapes stay open as P3 (R4-P3-1, R4-P3-2) |
| verify | ☑ pass | /verify run by the brain at the owner's request (hand run, not the hook), session 7e4786d1-97b6-42d7-90da-33880ed6856b, commit 109bf507c1e60621266374012c33bc44fd6ea6e9 — pass (see `## Fix round after the hand /verify, 2026-11-30`). Earlier hand runs: fail at `f1e05c27` (V-1), fail at `3380e058` (V-2) |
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

---

## Review: round 5

Reviewer: independent QA reviewer, fresh context. Commit `3380e058aac57ac98df3329bffe2ef90c0ded4ea`, diff `main...3380e058`; attention on `d5c3af5b` and `3380e058` (after `cbc7c21a`). Baseline: `git show main:scripts/board_view.py`.

**Verdict: PASS** (0 P0, 0 P1, 0 P2, 3 P3).

Tests: the two task files `98 passed in 5.37s`; `tests/test_companion_doctrine.py tests/test_board_triage.py` `33 passed in 1.33s`. Full suite not run. Security review skipped (Risk Low). No code fix applied. Since `cbc7c21a` only `drop_bold`, `closes_bold`, the new `in_glob_list` and two regexes in `scripts/board_view.py` changed, plus 7 test lines; the backtick and row-shape code is the same as round 4.

### Hand /verify finding V-1 and the commits after round 4

| Finding | Status | Run evidence |
|---------|--------|--------------|
| V-1 `globs **.py,**.js and **bold** text` | fixed | Renders `globs **.py,**.js and bold text` (test run and `render` on a scratch board). `,**.js,**.ts` three-glob list plus a bold pair: `**.py,**.js,**.ts and bold` |
| dotted first glob (`**.d.ts,**.js`, `**.tar.gz,**.zip`) | fixed | `GLOB_HEAD` as `\.\w+,` only: `2 failed, 68 passed`, the two dotted cases among them |
| the new test covers the fix | pass | `in_glob_list` left out of the opener check: `5 failed, 65 passed` in the task file |

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | pass (R4-P3-1 still open) | Not touched since round 4; its tests are in the 98 |
| 2 | pass | Not touched since round 4 |
| 3 | pass (R4-P3-4 still open) | Not touched since round 4 |
| 4 | pass (see R5-P3-1) | V-1 input, the dotted and three-glob lists, and `**.py and **.md`, `src/**/x`, `**Done.**` in the 98. 300,000 random strings of bold marks, globs, dots, commas, slashes and spaces: `drop_bold` equals the old pattern on every string that holds no `**.x,**` or `,**.x` shape (0 differ). 1,460 distinct historical board lines with `**` from 921 board revisions: 0 differ from the old pattern |
| 5 | pass | `render` of one field with 20,000 repeats: `**a ` 0.009 s, `(**a ` 0.016 s, `"**a ` 0.018 s, `**.py,**.js ` 0.054 s, `a,**.b ` 0.041 s, `**.a.b,` 0.030 s (limit 5 s) |
| 6 | pass (R4-P3-2 still open) | Not touched since round 4 |
| 7 | pass | Not touched since round 4 |
| 8 | pass | `render` of `main` and branch equal on this worktree's `PROJECT_KANBAN.md` (`True`, 346 `<article`) |

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

None.

### P3 — Optional

| # | File:line | Finding | Failing input (main to branch) | Conf. |
|---|-----------|---------|--------------------------------|-------|
| R5-P3-1 | `scripts/board_view.py:37,75-77` | AC 4, a real bold pair that starts with a dot right after a `,` is read as a glob and keeps its stars; rare, and the cost of the `,**.x` rule the guide names | `a,**.env** and **x**`: `a,.env and x` to `a,**.env** and **x**`. `**x**,**.env** note`: `x,.env note` to `x,**.env** note`. 0 of 1,460 real board lines differ | 100 |
| R5-P3-2 | `scripts/board_view.py:37` | AC 4, a glob list with a space or a non-word extension still loses its stars when a bold pair follows, as on `main` (outside "joined by `,`") | `use **.py, **.js and **x** y`: `use .py, **.js and **x y` on both | 100 |
| R5-P3-3 | `tasks/TASK_REVIEW_T394.md` (Evidence, Auto decisions) | Paper, not code: the Evidence `verify` row still reads `fail` at `f1e05c27`, the `Paused:` line still waits for the owner's choice, and the Checks line still counts 93 tests; the working tree also holds an uncommitted second `Paused:` line (trace and active-task text) | Update after the next `/verify` | 100 |

R4-P3-1 to R4-P3-4 are unchanged by these commits and stay open as listed in round 4.

### Needs validation

None.

---

## Review: round 6

Reviewer: independent QA reviewer, fresh context. Commit `b0e19bd4c2144eb5d134de0e6175cadbfbca27be`, diff `main...b0e19bd4`; attention on `b0e19bd4` (after round 5 at `3380e058`). Baseline: `git show main:scripts/board_view.py`.

**Verdict: PASS** (0 P0, 0 P1, 0 P2, 3 P3).

Tests: the two task files `99 passed in 5.42s`; `tests/test_companion_doctrine.py tests/test_board_triage.py` `33 passed in 1.05s`. Full suite not run. Security review skipped (Risk Low). No code fix applied. The `Skill({ skill: "code-review" })` tool was not available in this reviewer's tool list, so the diff was read and run by hand; the Supervisor must not count this round as a code-review Skill call. Since `3380e058` only `GLOB_TAIL` in `scripts/board_view.py` changed (one regex) plus one test row; the backtick, row-shape and Blocked code is the same as round 5.

### Hand /verify finding V-2 and commit b0e19bd4

| Finding | Status | Run evidence |
|---------|--------|--------------|
| V-2 `a,**.env** and **x**` | fixed | `drop_bold` gives `a,.env and x` (same as main). `**x**,**.env** note` gives `x,.env note`; `a,**.env**`, `a,**.env**, b`, `a,**.env**.`, `(a,**.env**) **y**` and `x,**.a.b** **y**` equal main |
| V-1 still holds | pass | `globs **.py,**.js and **bold** text` gives `globs **.py,**.js and bold text`; `a,**.py,**.js **x**` keeps the list |
| the new test row covers the fix | pass | With `GLOB_TAIL` set back to the round 5 pattern `\*\*\.\w` (in a scratch run, not in the file) `drop_bold("a,**.env** and **x**")` gives `a,**.env** and x`, not the row's `a,.env and x` |

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | pass (R4-P3-1 still open) | Not touched since round 4; tests are in the 99 |
| 2 | pass | Not touched since round 4 |
| 3 | pass (R4-P3-4 still open) | Not touched since round 4 |
| 4 | pass (see R6-P3-1, R5-P3-2) | The V-1 and V-2 inputs, dotted and three-glob lists, `**.py and **.md`, `src/**/x`, `**Done.**` in the 99. 300,000 random strings over `**`, `.`, `,`, `a`, space, `/`, `x`, `env`: `drop_bold` equals the old pattern on every string that holds no `**.x,**` or `,**.x` shape (0 differ). 745 distinct board lines with `**` from the last 400 revisions of `PROJECT_KANBAN.md`: 0 differ from the old pattern |
| 5 | pass | `inline` of one field with 20,000 repeats: `a,**.b ` 0.043 s, `**.a.b,` 0.033 s, `a,**.env` 0.031 s, `a,**.e**` 0.056 s (limit 5 s) |
| 6 | pass (R4-P3-2 still open) | Not touched since round 4 |
| 7 | pass | Not touched since round 4 |
| 8 | pass | `render` of `main` and branch equal on this worktree's `PROJECT_KANBAN.md` (`True`, 346 `<article`) |

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

None.

### P3 — Optional

| # | File:line | Finding | Failing input (main to branch) | Conf. |
|---|-----------|---------|--------------------------------|-------|
| R6-P3-1 | `scripts/board_view.py:37` | AC 4, `GLOB_TAIL` still reads a bold pair as a glob when the dotted text ends in a character that is not a word character: the same class as R5-P3-1, a narrower form of it; rare | `a,**.env.** and **x**`: `a,.env. and x` to `a,**.env.** and x`. `a,**.e-nv** and **x**`: `a,.e-nv and x` to `a,**.e-nv** and x`. 0 of 745 real board lines differ | 100 |
| R6-P3-2 | `tests/test_t394_board_view_cases.py:62-70` | The V-2 fix has one test row. R5-P3-1 named a second shape, `**x**,**.env** note` (a bold pair before the comma); no test holds it. The fix covers it today | `GLOB_TAIL` set to the round 5 pattern: `**x**,**.env** note` gives `x,**.env** note`, and no test fails on that input | 100 |
| R6-P3-3 | `tasks/TASK_REVIEW_T394.md` (Evidence, Auto decisions) | Paper, not code: the Evidence `verify` row still reads `fail` at `f1e05c27` and the `Paused:` lines still wait for the owner's choice; the second `Paused:` line is uncommitted in the working tree (trace and active-task text). R5-P3-3 is therefore still open | Update after the next `/verify` | 100 |

R5-P3-2 and R4-P3-1 to R4-P3-4 are unchanged by this commit and stay open as listed in rounds 4 and 5.

### Needs validation

None.

---

## Review: round 7

Reviewer: independent QA reviewer, fresh context. Commit `f0cd33ccd0e8dadc639a16510bc406ff75a8dea8`, diff `main...f0cd33cc`; attention on `f0cd33cc` (after round 6 at `b0e19bd4`). Baseline: `git show main:scripts/board_view.py`.

**Verdict: PASS** (0 P0, 0 P1, 0 P2, 3 P3).

Tests: the two task files `104 passed in 5.73s`; `tests/test_companion_doctrine.py tests/test_board_triage.py` `33 passed in 1.12s`. Full suite not run. Security review skipped (Risk Low). No code fix applied. The `Skill({ skill: "code-review" })` tool was not available in this reviewer's tool list, so the diff was read and run by hand; the Supervisor must not count this round as a code-review Skill call. Since `b0e19bd4` only `GLOB_HEAD` and `GLOB_TAIL` in `scripts/board_view.py` changed (two regexes) plus five test rows; the backtick, row-shape and Blocked code is the same as round 6.

### Commit f0cd33cc (round 6 findings R6-P3-1 and R6-P3-2)

| Finding | Status | Run evidence |
|---------|--------|--------------|
| R6-P3-1 `a,**.env.** and **x**`, `a,**.e-nv** and **x**` | fixed | `drop_bold` gives `a,.env. and x` and `a,.e-nv and x` (same as main). With `GLOB_TAIL` at the round 6 pattern both rows fail |
| `**.env,** then **x** y`, `**.NET,** and **x** y` | fixed | Give `.env, then x y` and `.NET, and x y` (same as main). With `GLOB_HEAD` at the round 6 pattern (or `,\*\*.` in place of `,\*\*[\w./]`) both rows fail |
| R6-P3-2 `**x**,**.env** note` | fixed, row added | Gives `x,.env note`. The row does not fail with either regex set back (it already held at round 6), so it guards no change of this commit |
| V-1 and V-2 still hold | pass | The V-1 and V-2 rows and the three-glob and dotted lists are in the 104 |

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | pass (R4-P3-1 still open) | Not touched since round 4; its tests are in the 104 |
| 2 | pass | Not touched since round 4 |
| 3 | pass (R4-P3-4 still open) | Not touched since round 4 |
| 4 | pass (see R7-P3-1, R5-P3-2) | 262,694 distinct random strings over `**`, `.`, `,`, `a`, space, `/`, `x`, `env`, `-`, `*`, `(`, `)`: `drop_bold` differs from the old pattern on 10, all of them holding `**.x,**` or `,**.x`; none keeps fewer marks than main. 60,000 planted lists of 2 to 4 word-extension globs joined by `,` with one bold pair before or after (the pair held `x`, `bold text`, `.env`, `a.b`, `Done.`, `(x)`, `.x.`): 0 wrong, every glob keeps its stars and the pair loses its marks. Joined by `, ` (a space): wrong on about 5,100 of the same inputs, as on `main` (R5-P3-2). 1,332 distinct board lines with `**` from 828 revisions of `PROJECT_KANBAN.md`: 0 differ from the old pattern |
| 5 | pass | `inline` of one field with 20,000 repeats: `**x ` 0.007 s, `a,**.b ` 0.037 s, `**.a.b,**.` 0.059 s, `**.env,** ` 0.049 s; `drop_bold` of `**.a,**.b,` 0.057 s, `**.a,**.b ,` 0.071 s (limit 5 s) |
| 6 | pass (R4-P3-2 still open) | Not touched since round 4 |
| 7 | pass | Not touched since round 4 |
| 8 | pass | `main` and branch `board_view.py` on this worktree's `PROJECT_KANBAN.md`: 346 `<article`, 0 differ |

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

None.

### P3 — Optional

| # | File:line | Finding | Failing input (main to branch) | Conf. |
|---|-----------|---------|--------------------------------|-------|
| R7-P3-1 | `scripts/board_view.py:38` | AC 4, a bold pair that starts with a dot right after a `,` and holds a `,` before its closing `**` keeps its marks; the branch keeps what `main` drops, the same class as R5-P3-1 and R6-P3-1. The cause is `,` in `[^\s*,]*` of `GLOB_TAIL`: `**.env,**` has no closing `**` in the lookahead, so it reads as a glob. Rare: 0 of 1,332 real board lines differ | `a,**.env,** then`: `a,.env, then` to `a,**.env,** then`. `x,**.py,** and **y**`: `x,.py, and y` to `x,**.py,** and y`. `**x**,**.env,** y`: `x,.env, y` to `x,**.env,** y`. `py,**.js,js**`: `py,.js,js` to `py,**.js,js**` | 100 |
| R7-P3-2 | `scripts/board_view.py:38`, `tests/test_t394_board_view_cases.py:62-73` | The `,` in `[^\s*,]*` of `GLOB_TAIL` is pinned by no test, and it adds the R7-P3-1 shapes. A copy of the script with `[^\s*]*` (no `,`) passes the whole `tests/test_t394_board_view_cases.py` and the `test_t362_board_view.py` cases, except the manifest row that reads the real tree (a scratch-copy artifact), and it equals `main` on the R7-P3-1 inputs. A comma-joined list keeps its stars without it, because `GLOB_HEAD` holds each inner glob. Drop the `,` or add a row that needs it | `a,**.env,** then` with `[^\s*]*` gives `a,.env, then` (as `main`); 7 of 300,000 random strings differ between the two regexes, all in favour of `main` | 100 |
| R7-P3-3 | `tasks/TASK_REVIEW_T394.md` (Evidence, Auto decisions) | Paper, not code: the Evidence `verify` row still reads `fail` at `f1e05c27`, the first `Paused:` line still waits for the owner's choice, and the Checks line counts 93 tests. The second `Paused:` line is uncommitted in the working tree (trace and active-task text). R5-P3-3 and R6-P3-3 are therefore still open | Update after the next `/verify` | 100 |

Also seen, not counted: `**.py,**..js and **b**` gives `**.py,..js and **b` (the `..` stops `GLOB_TAIL`; `main` drops all marks, so this is no worse for the first glob and keeps one mark of the pair). A path with a double dot is not a glob, so this is left out.

R6-P3-2 is closed by the new row. R5-P3-2 and R4-P3-1 to R4-P3-4 are unchanged by this commit and stay open as listed in rounds 4 and 5.

### Needs validation

None.

---

## Review: round 8

Reviewer: independent QA reviewer, fresh context. Commit `109bf507c1e60621266374012c33bc44fd6ea6e9`, diff `main...109bf507`; attention on `109bf507` (after round 7 at `f0cd33cc`). Baseline: `git show main:scripts/board_view.py`.

**Verdict: PASS** (0 P0, 0 P1, 0 P2, 2 P3).

Tests: the two task files `106 passed in 6.33s`; `tests/test_companion_doctrine.py tests/test_board_triage.py` `33 passed in 1.22s`. Full suite not run. Security review skipped (Risk Low). No code fix applied. The `Skill({ skill: "code-review" })` tool was not available in this reviewer's tool list, so the diff was read and run by hand; the Supervisor must not count this round as a code-review Skill call. Since `f0cd33cc` one regex changed (`GLOB_TAIL`: the class `[^\s*,]*` is now `[^\s*]*`) plus two test rows; the backtick, row-shape and Blocked code is the same as round 7.

### Commit 109bf507 (round 7 findings R7-P3-1 and R7-P3-2)

| Finding | Status | Run evidence |
|---------|--------|--------------|
| R7-P3-1 `a,**.env,** then`, `x,**.py,** and **y**`, `**x**,**.env,** y`, `py,**.js,js**` | fixed | `drop_bold` gives `a,.env, then`, `x,.py, and y`, `x,.env, y`, `py,.js,js` (all equal to main) |
| R7-P3-2 the `,` in the class is pinned by no test | fixed | Two rows added (`a,**.env,** then`, `x,**.py,** and **y**`). With `GLOB_TAIL` set back to `[^\s*,]*` in a scratch copy: `3 failed, 103 passed`, the two new rows among them (the third is the manifest row, which reads the real tree and fails in any scratch copy) |
| Side effect of dropping the `,` from the class | none found | Over 694,239 distinct strings (every string up to 5 pieces, plus 600,000 random ones of 6 to 12 pieces, from `**`, `.`, `,`, `a`, space, `/`, `x`, `*`, `env`, `-`): the branch differs from `f0cd33cc` on 23 strings, all of the shape `,**.x,**` or a near one; on each of the 23 the branch equals main. None of the 23 keeps more marks than main |
| A glob of a comma list loses its stars | not found | 470,400 lists of 2 to 5 globs (`.py .js .env .ts .a.b .NET .x`) with 5 heads and 6 tails (a space, a word, a bold pair, a dot, a bracketed bold pair): every list keeps all its stars, 0 lost. 120,000 planted lists of 2 to 4 globs with one bold pair before, after or in brackets: 0 lost. The longer class makes `GLOB_TAIL` fail when a `**` follows in the same word, but `GLOB_HEAD` holds each inner glob, so only a last glob with a `**` stuck to it can fail (see "Also seen") |

### Acceptance Criteria

| AC | Result | Run evidence |
|----|--------|--------------|
| 1 | pass (R4-P3-1 still open) | Not touched since round 4; its tests are in the 106 |
| 2 | pass | Not touched since round 4 |
| 3 | pass (R4-P3-4 still open) | Not touched since round 4 |
| 4 | pass (see R8-P3-1, R5-P3-2) | Branch keeps more `**` than main on 178 of the 694,239 strings; 9 of them hold a `**.x,**` head, the rest are the shape in R8-P3-1 (a bold pair ending in `,` before `**.word`). None keeps fewer marks than main. 1,435 distinct board lines with `**` from 878 revisions of `PROJECT_KANBAN.md`: `inline` of the branch and of main differ on 2 lines, both on a triple backtick inside prose (AC 1 change), none on bold |
| 5 | pass | `inline` of one field with 20,000 repeats: `**x ` 0.012 s, `a,**.b ` 0.059 s, `**.env,** ` 0.060 s, `**.a,**.b,` 0.087 s, `**.a,**.b ,` 0.150 s, `a,**.env,**` 0.059 s, `**.a.b,**.` 0.105 s; `x,**.a,` 0.088 s; a 20,000-piece run of `a,**.b.c,` 0.003 s (limit 5 s) |
| 6 | pass (R4-P3-2 still open) | Not touched since round 4 |
| 7 | pass | Not touched since round 4 |
| 8 | pass | `scripts/board_view.py --out` on this worktree's `PROJECT_KANBAN.md`, branch and main: 346 `<article` each, `cmp` finds the two pages identical |

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

None.

### P3 — Optional

| # | File:line | Finding | Failing input (main to branch) | Conf. |
|---|-----------|---------|--------------------------------|-------|
| R8-P3-1 | `scripts/board_view.py:38` | AC 4, a bold pair whose text ends in a `,` right before a dotted word keeps its marks; the branch keeps what `main` drops. The closer `,**.env` reads as the tail of a glob list (`GLOB_TAIL` after a `,`). This is the mirror of R5-P3-1 (a pair that starts with a dot after a `,`); the same cost of the `,**.x` rule, not new in this commit (`f0cd33cc` gives the same). Rare: 0 of 1,435 real board lines differ | `**Note,**.env stays`: `Note,.env stays` to `**Note,**.env stays`. `**x,**.env and **y**`: `x,.env and y` to `x,**.env and **y`. `see **a,**.py`: `see a,.py` to `see **a,**.py` | 100 |
| R8-P3-2 | `tasks/TASK_REVIEW_T394.md` (Evidence, Auto decisions) | Paper, not code: the Evidence `verify` row still reads `fail` at `f1e05c27`, the first `Paused:` line still waits for the owner's choice, and the Checks line counts 93 tests (now 106). The second `Paused:` line and the round 5 to 7 sections are uncommitted in the working tree. R7-P3-3, R6-P3-3 and R5-P3-3 are therefore still open | Update after the next `/verify` | 100 |

Also seen, not counted: a list whose last glob has a bold pair stuck to it with a `,` and no space still loses a star, as on `main`: `**.js,**.env,**(x)**` gives `**.js,.env,(x)**` (main `.js,.env,(x)`); `**.py,**.js**` gives `**.py,.js` (main `.py,.js**`). `**(x)**` after a `,` with no space, or a glob with `**` at its end, cannot be told from a pair; the result is wrong for one reading, as it is on `main` for the other. R5-P3-2 (a space inside the list) and R4-P3-1 to R4-P3-4 are unchanged by this commit and stay open as listed in rounds 4 and 5.

R7-P3-1 and R7-P3-2 are closed by this commit.

### Needs validation

None.

---

## Fix round after the hand /verify, 2026-11-30

Owner: "go on with the fix round … Fix the failing case (a glob and a bold pair in the same field), add a test that has that exact input, run code-review, then get a new Reviewer pass and run /verify T394 again on the fixed commit." Session 7e4786d1-97b6-42d7-90da-33880ed6856b. Nothing merged or pushed.

### Commits

| Commit | What | Found by |
|--------|------|----------|
| `d5c3af5b` | A glob of a comma list (`**.py,**` head, `,**.x` tail) opens and closes no bold; test `test_a_glob_list_and_a_bold_pair_in_one_field` with the exact V-1 input | /verify V-1 |
| `3380e058` | `GLOB_HEAD` takes a dotted extension (`**.d.ts,**.js`, `**.tar.gz,**.zip`) | code-review CR-1 (P1) |
| `b0e19bd4` | `,**.env**` is a bold pair, not a glob | /verify V-2 at `3380e058` |
| `f0cd33cc` | A later glob is one only if no `**` closes it; a first glob only if the next item starts a glob (`a,**.env.**`, `a,**.e-nv**`, `**.env,** then`, `**.NET,** and`) | Reviewer round 6 R6-P3-1, R6-P3-2 |
| `109bf507` | `GLOB_TAIL`'s scan no longer stops at `,` (`a,**.env,** then`) | Reviewer round 7 R7-P3-1, R7-P3-2 |

Tests: the two task files `106 passed` at `109bf507`. Each new test row failed before its fix commit (red, then green).

### code-review (Skill, called by the Supervisor)

| Run | Range | Result |
|-----|-------|--------|
| 1 | `ad1b77a7..d5c3af5b` | 1 P1 (CR-1, fixed in `3380e058`), 1 P3 (CR-2: a glob list joined by `, ` or a single glob still loses its stars before a bold pair, as on `main`) |
| 2 | `3380e058..b0e19bd4` | no P0-P2; 1 P3 (a glob list that ends in a closing `**`, `see **.py,**.env** and`, reads its last item as bold: the input is ambiguous) |
| 3 | `b0e19bd4..f0cd33cc` | no P0-P2; fuzz of 298,564 strings with no glob shape: 0 differ from `main`'s `BOLD` |
| 4 | `f0cd33cc..109bf507` | no P0-P2; fuzz of 300,000 strings: 0 keep more marks than `main` outside glob shapes; 60,000 planted comma lists: 0 lose stars; worst shapes 0.12 s |

Lane check (warn-only): `lane: C1, 4 files, 478 lines, EXCEEDS (lines 478 > 250); unpredicted: tasks/TASK_GUIDE_T394.md`.

### Reviewer rounds

Rounds 5-8 above, all PASS, P3 only. Rounds 5-8 reviewed by hand: the `qa-expert` agent has no Skill tool, so no Reviewer could call `code-review` (kit gap, outside T394).

### /verify (hand run) at `3380e058`: FAIL

`a,**.env** and **x**` showed `a,**.env** and x`; `main` shows `a,.env and x` (V-2). Fixed in `b0e19bd4`.

### /verify (hand run) at `109bf507`: PASS

Method: cold start, CLI surface. `python3 scripts/board_view.py --out <page>` on a crafted board in a scratch folder and on this worktree's `PROJECT_KANBAN.md`; `main:scripts/board_view.py` on the same input. No tests run.

| AC | Input | Result |
|----|-------|--------|
| 1 | `` `a\|b\` then `x|y` ``; ``don`t split `x|y` here`` | ✅ `<code>a\|b\</code> then <code>x|y</code>`, chips kept; `<code>x|y</code>` |
| 1 | another stray tick: ``stray ` tick `x|y` `` | ✅ splits, as `main` does |
| 3 | `* [ ]` bullet, `- [ ] T005 — …`, `- [ ] ABC-12 \| …`; `- [ ] UTF-8 handling` | ✅ three cards; no card |
| 4 | `globs **.py,**.js and **bold** text` (V-1) | ✅ `globs **.py,**.js and bold text` |
| 4 | `**.d.ts,**.js`, `**.tar.gz,**.zip`, three globs, `--include=**.py,**.js`, glob list inside a bold pair, `src/**/x` | ✅ stars kept, bold dropped |
| 4 | `a,**.env**`, `a,**.env.**`, `a,**.e-nv**`, `**.env,** then`, `**.NET,** and`, `a,**.env,** then`, `x,**.py,** and **y**`, `**x**,**.env** note` | ✅ all equal to `main` (bold marks dropped) |
| 5 | 20,000 `**x ` openers; 20,000 `,**.a` globs then `**b**` | ✅ whole run 0.09 s; bold dropped after the list |
| 6 | `[T009](tasks/x.md)`, `\| — \|`, `\| - \|`, a second table's header | ✅ cards `T009`, `T010` only |
| 7 | blank `**Last updated**:`; `--watch --out ro/page.html` in a read-only folder | ✅ no note; `board_view: cannot write ro/page.html: Permission denied`, exit 2 |
| 8 | this worktree's `PROJECT_KANBAN.md`, branch vs `main` | ✅ `cmp`: the two pages are identical |

### Open P3s (accepted, not fixed)

- `globs **.py, **.js and **bold** text` (a list joined by `, `) and `--include=**.py and **bold** text` (one glob) still lose stars, as on `main` (R5-P3-2, CR-2): AC 4 names globs joined by `,`.
- `**Note,**.env stays` keeps its marks; `main` drops them (R8-P3-1). The input reads as a bold pair or as a glob after a comma.
- `see **.py,**.env** and`, `**.py,**.js**`: a last glob with `**` stuck to it reads as bold (ambiguous; `main` has the same flaw).
- R4-P3-1 to R4-P3-4 unchanged.

### Process notes

- The active-task file `.claude/hooks/.state/active_task.d/<session>` was written once, before the owner's instruction "Do not write under .claude/hooks/". Nothing was written there after it.
- The Reviewer spawn prompts carry no memory slice and no Startup reads block, by the Stage 4 rule; the `pre_agent` hook warned about both (advisory).
