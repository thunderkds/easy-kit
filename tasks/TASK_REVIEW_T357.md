# TASK_REVIEW — T357: One "minimum you need to know" page on the site

> Sibling of `tasks/TASK_GUIDE_T357.md`. Everything here is **filled by the reviewer at Stage
> 4/5** — it is deliberately NOT in the guide, because the implementing agent re-reads the guide on
> every turn and never fills these two sections.
>
> Consumers resolve each section **guide first, this file second** (`.claude/hooks/lib/guide_sections.py`):
> a legacy guide that still carries these sections inline keeps working unchanged, and a stray
> review file can never override an inline section.

---

## Auto decisions

Mode: auto

---
1. The `index.html` link sits after `<main>`, at the bottom of the page, because `<main>` is at its 300-word cap — SAFER OPTION: no existing words are cut ⚠ decided for you — please review
2. The reviewer's P2 on that link is accepted, not fixed — SAFER OPTION: moving it means cutting words from the home page ⚠ decided for you — please review
Resolved 2026-11-28: the stop check ran before the review; the lines below and the `code-review` call answer it.
Checks: tests `python3 -m pytest -q tests/test_t357_start_page.py` — 5 passed; the guide's Verification Command — 235 passed, 2 failed (both also fail without this change); reviews — `Reviewer: T357` round 1 FAIL at `a827ee75` (1 P1, fixed), round 2 PASS at `422bac57`; `code-review` — no open P0 or P1; real run — screenshots at 375, 768 and 1280 px on `a827ee75`, before the wording fix (auto-checked, not /verify)
Memory: `memory/learnings.md` — "The `[admin]` loop: touching an unfinished ticket blocks every later merge"
Resumed: 2026-11-28 — the user answered "continue [admin]" to the request to resume T379 and T205; T379 is merged
3. T357 resumed after its park — RULE: `docs/claude-md/tracks.md` § Stops that stay
Resumed: 2026-11-28 — the user answered "just continous the work [admin]" to the request to rebuild this branch; read as a yes. Rebuilt on `main` `8d2335cf` as `feat/t357-start-page-v2`; the old branch `feat/t357-start-page` is kept at `033a48f1`
4. In the rebuilt change log both new lines are kept, T357 before T379 (the order the work was planned), and the count is 109 — RULE: `site/docs.html` § Change log
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 28cb612a-2c6a-4be5-b175-5645065a5573, commit 73dbfca06abbc0d82eae6c217e9103b281fce33d, log .claude/verify-runs/T357-73dbfca06abb.log); the home page link is not in view on first load; body text is 15 px on the whole site (older); the 2 older site test failures
Checks (rebuilt branch): `python3 scripts/agent_ws.py run -- python3 -m pytest tests/test_site*.py tests/test_t357_start_page.py` — 254 passed, 2 failed (the same two older failures)
Resolved 2026-11-28: the first close-out refused Gate 6 on the design-system row; the row's Notes were reworded.
Closed: row moved to Done 2026-11-28 — auto verify pass (session 28cb612a-2c6a-4be5-b175-5645065a5573, commit 73dbfca06abbc0d82eae6c217e9103b281fce33d); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | `tests/test_t357_start_page.py`. Red before the page existed: "5 failed in 0.11s" (FileNotFoundError site/start.html). Now: "5 passed in 0.02s" |
| Verification command run | ☐ pass / ☐ fail | Not ticked: exit is non-zero because of 2 failures that also happen without this change (`git stash push -u`, same command minus the new test: "2 failed, 230 passed"). Output now: FAILED tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs<br>FAILED tests/test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load<br>2 failed, 235 passed in 0.85s |
| Negative cases hold | ☑ pass / ☐ fail | Mutation: a sixth `<section id="sixth">` added to start.html (`git diff --no-index --stat`: "1 file changed, 4 insertions(+)") gave "FAILED tests/test_t357_start_page.py::test_ac1_ac2_exactly_the_five_topic_sections_in_order ... 1 failed, 4 passed"; page restored |
| verify | ☑ pass | auto-run by hook, session 28cb612a-2c6a-4be5-b175-5645065a5573, commit 73dbfca06abbc0d82eae6c217e9103b281fce33d, log .claude/verify-runs/T357-73dbfca06abb.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | The 5 changed files, the site tests that pin them and the doctrine the page quotes; `lane: C1, 5 files, 175 lines, FITS` |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Not ticked: `python3 -m pytest tests -q` with the change: "90 failed, 2314 passed"; with the change stashed (`-u`): "90 failed, 2309 passed" (difference: the 5 new tests; counts compared, not the failure names). `.claude/hooks/tests/` not run |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☑ N/A | Neither companion tool was run by the implementer |
| **UI: Visual regression (diff or verdict pasted)** | ☑ pass / ☐ fail / ☐ N/A | LLM vision on `/tmp/claude-1000/-home-hungnguyenhuu-workspace-pets-personal-agentic-claude/13cedc16-9cb4-42cd-a225-3e139e05d864/scratchpad/t357-shots/start-375.png`, `start-768.png`, `start-1280.png`, `start-fold-1280.png` against `docs-fold-1280.png`: same header, mint eyebrow, h1/h2, lead, secondary buttons (start has no sidebar, as the story page). `index-375/768/1280.png`: the only addition seen is the "New here? Start with five basics" button below "Go deeper" |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ pass / ☐ fail / ☐ N/A | start.html has no style element and no style attribute (asserted by test_ac5); it and the new index.html link use only existing theme.css classes (content, story, hero, eyebrow, lead, btn, btn-secondary); theme.css unchanged; test_no_hex_colour_and_no_third_party_asset passes for index/docs |
| **UI: Responsiveness at target viewports** | ☑ pass / ☐ fail / ☐ N/A | Headless Chrome, page in an iframe of the target width: start and index at 375: clientWidth=360 scrollWidth=360; 768: 753/753; 1280: 1265/1265 (15px is the scrollbar). tap_probe at 375 on start.html: "0 under 44px"; new index link 243x44 at 375. Taken on `a827ee75`; round 1's reviewer reproduced the widths; the later commit changes text only |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**:

```
$ date; ls site; grep -c start.html site/index.html README.md
2026-11-28T04:25:37Z
38aa0800
fonts
docs.html
index.html
theme.css
README.md:0
site/index.html:0
index.html words 300
```

**AFTER**:

```
2026-11-28T04:34:45Z
8b4aa1db
docs.html
fonts
index.html
start.html
theme.css
site/index.html:1
README.md:1
index.html words 300
```

**DELTA**: A new user can open one page from the home page or the README and read the five things they meet first.

**WITNESS**: captured by the implementing agent (frontend-developer) on 2026-11-28; not yet confirmed from `memory/event-trace/T357.jsonl` by a second party.

---

## Reviewer findings

Reviewer: independent qa-expert spawn, 2026-11-28, commit `a827ee7570f25943a6d6f58aee1a99e7f149f315`, diff `main...a827ee75` (main = merge base = `38aa0800`).

**Verdict: FAIL** (one P1, on AC 4; a text-only fix).

`Skill({ skill: "code-review" })` did **not** run: the call returned `No such tool available: Skill`. This is a manual review of the diff. It does not count as a `code-review` Skill call in the trace.

### Findings

1. **P1, AC 4, `site/start.html` `#board`.** The page says: "A task moves from `Todo` to `In Progress`, then `Ready for Review`, then `Done`." This is not true for a minimal-track task. `docs/claude-md/tracks.md` `## Minimal-track flow` step 7: "Add one board row under Ready for Review in `PROJECT_KANBAN.md`". The same page introduces both tracks. Fix: limit the sentence to the extended track, and say that a minimal-track task is added at `Ready for Review`.
2. **P2, `site/index.html:216-218`, link placement.** The link is outside `<main>`. `<main>` already holds 300 words (Demonstration: "index.html words 300"), and `tests/test_site_story.py::test_main_holds_at_most_300_words` caps `<main>` at 300. So the new words are not counted by that cap. The Evidence does not say this. In `index-1280.png` the button also sits alone below "Go deeper", after a large gap, at the very bottom; a new user is unlikely to see it. AC 3 is still met. The Supervisor decides: accept and record it, or move the link into `<main>` (hero actions) and cut as many words.
3. **P2, AC 4, `#track`.** "a screen to design" is narrower than the rule. `tracks.md` `## Track rule`: "A UI component: the Gate 6 design Evidence rows do not fit a Decision record" (any UI component, not only a new design). A reader can think that a small UI change is minimal track. The list also omits the user-data row; "For example" covers that omission. Suggested text: "any change to a screen".
4. **P3, `#merge-gate`.** "It blocks the command while an open task that it checks has no passing `verify` result" is incomplete: an `In Progress` task of this session blocks whatever its result says (`pre_bash_block_unsafe_merge.py` `main()`: "Tasks still In Progress"; `tracks.md` `## Hooks for a task with no guide`). "which shows that the work really runs" is also not true for a `skip-pass` (docs-only) result.
5. **P3, `#task-guide`.** "Without a guide, no code is written." is true only on the extended track. The paragraph starts with that scope, but the next paragraph says the minimal track has no guide. "On this track, ..." removes the doubt.
6. **P3, `#board`.** "The Supervisor keeps it up to date." In auto mode the hook, not the Supervisor, moves a row to `Done`.
7. **P3, tests.** `test_ac4_...` checks only that each `<code>` word exists in the doctrine. It cannot catch findings 1 or 3. AC 4 rests on this manual check. AC 5 sideways scroll has no automated test.

### AC 4, sentence check

All other sentences agree with `AGENTS.md` and `tracks.md`: the one-line track statement; the minimal-track steps (short form); `full` / `minimal`; `[ticket]` (one at a time, pushes the task branch, no merge); `[admin]` (up to 3, merge and push after a pass, first questions on a new project); `[stop]`; session duration and resume; `[auto]` (one request, no merge or push); guide path and content; `MINIMAL_LOG.md`; the reviewer requirement; "merges only when you ask" without `[admin]`; Claude Code only.

### Acceptance Criteria

| AC | Result |
|----|--------|
| 1 five sections in order | pass |
| 2 no other topic section | pass (the hero and the two return buttons are not topic sections) |
| 3 links from index and README | pass |
| 4 agrees with doctrine | **fail** (finding 1) |
| 5 theme.css, no other host, no sideways scroll | pass |

### Evidence rows, reproduced

- New tests: 5 pass. Red first: not reproduced exactly. With `start.html` removed from an export of the head commit, "4 failed, 1 passed" (the index/README test passes because the links exist there). The implementer's "5 failed" was before the links.
- Verification command (in the worktree): "2 failed, 235 passed", the same two names as claimed. Both are also in the full-suite failures on base (see smoke note).
- Negative case: a sixth section gave "1 failed, 4 passed" on `test_ac1_ac2_exactly_the_five_topic_sections_in_order` (run on a scratch export).
- Responsiveness: headless Chrome re-run gave the claimed values for both pages: 360/360, 753/753, 1265/1265. The 44px tap probe was not re-run.
- Visual and design system: viewed `start-375.png`, `start-fold-1280.png`, `index-1280.png`; no overlap; no `<style>` or `style=`; `theme.css` unchanged. The other screenshots were not viewed.
- BEFORE: second-party check done. `memory/event-trace/T357.jsonl` line 24 is the capture call at 04:25:37Z; the implementation commit `8b4aa1db` is at 04:34:44Z.
- `.claude/hooks/tests/` was not run.
- Outside the diff: `## Auto decisions` holds only a hook `Paused:` line (no decision line, `Checks:`, `Memory:` or `Not done:`). Auto close-out needs these.
- Smoke suite, reproduced: worktree head "90 failed, 2314 passed"; scratch clones: base `38aa0800` "90 failed, 2309 passed", head `a827ee75` "90 failed, 2314 passed". The sorted failing test names of base and head are identical (`diff` exit 0), which closes the implementer's "counts compared, not the failure names". No regression from this diff. The suite is not green on base, so the row cannot read pass.

### Round 2

Reviewer: independent qa-expert spawn, 2026-11-28, commit `422bac57c62e3949e831452d6568aa13837b5dc5`, fix diff `a827ee75..422bac57 -- site/start.html` (4 lines changed).

**Verdict: PASS** (no P0, P1 or P2 open; two P3 notes). Manual review: no `Skill` tool is available to this spawn, so `code-review` did not run as a Skill call.

Round-1 findings:

| # | Result |
|---|--------|
| 1 (P1, board) | Fixed. The four-step flow is limited to the extended track; "A minimal-track task is added at `Ready for Review`" agrees with `tracks.md` flow step 7. |
| 2 (P2, link outside `<main>`) | Accepted as is by the Supervisor (`<main>` is at its word cap). |
| 3 (P2, "a screen to design") | Fixed. "any change to a screen" covers the UI component row. |
| 4 (P3, merge gate) | Fixed. `In Progress` blocks; `Ready for Review` blocks without a passing `verify` result. Agrees with `main()` of `pre_bash_block_unsafe_merge.py`; "that it checks" covers the narrowed and exempt cases. The untrue "work really runs" clause is gone. |
| 5 (P3, no code without a guide) | Fixed. Limited to "On this track". |
| 6 (P3, who moves to `Done`) | Fixed. It matches the wording of `tracks.md` auto-mode table row 19. |
| 7 (P3, tests) | Not changed (outside `site/start.html`). AC 4 still rests on manual review. |

New notes:

- P3, `#board`: "after an automatic check passes in auto mode, a script moves the task to `Done`" leaves out that the script also needs Gates 5 and 6 and a complete report (`tracks.md` `### Auto close-out`). "can move" would be exact.
- P3, `#merge-gate`: the page no longer says what `verify` means.
- Outside this diff: `tracks.md` flow ("Merge is automatic only under `[admin]`") and `## Hooks for a task with no guide` read as if any minimal-track row at `Ready for Review` blocks; the hook and `### Auto verify` accept a passing minimal `verify:` line. The page agrees with the hook.

Tests: the Verification Command at `422bac57` gave "2 failed, 235 passed"; the two names are the ones round 1 found failing on base too (`test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, `test_every_section_shows_at_most_150_words_on_first_load`). Not re-run this round: full suite, screenshots, width checks (the change is text only).

AC 1 to 5: pass (AC 5 widths carried from round 1).

### Round 3 (rebuilt branch)

Reviewer: independent qa-expert spawn, 2026-11-28, commit `12e221ac6475498f4b8d783299e0fd8640adfe39`, diff `main...12e221ac` (main = merge base = `8d2335cf`).

**Verdict: PASS** (no P0 or P1 open; the accepted P2 on the home page link stands). Manual review: no `Skill` tool is available to this spawn.

- `site/start.html`, `site/index.html` and the new test are identical to `422bac57`; the change log count is 109 and matches 109 items.
- Guide Verification Command: "2 failed, 235 passed"; base gives the same two failures with identical error lines.
- Full `tests/` on scratch exports: base "99 failed, 2295 passed, 5 skipped", head "99 failed, 2300 passed, 5 skipped", identical failing names. This replaces the older counts in the Evidence table.
- P3: the Demonstration cites the old-branch commit `8b4aa1db` (rebuilt as `b10a9934`); the older notes on `#board`, `#merge-gate` and test coverage stand.

