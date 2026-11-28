# TASK_REVIEW — T192: `ui-test` skill — a real browser run fills the three UI design rows

> Sibling of `tasks/TASK_GUIDE_T192.md`. Filled by the Supervisor at Stage 4/5.

---

## Auto decisions

Mode: auto
1. Responsiveness row when a session drives one desktop viewport: pass leaves the Result unchecked, fail ticks fail — DEBATED: unchecked on pass, fail on fail (Advocate 1: unchecked on pass, fail on fail; Advocate 2: unchecked on pass, fail on fail) ⚠ decided for you — please review
2. A closed port stood in for a stopped container; the shared container was not stopped — RULE: tasks/TASK_GUIDE_T192.md § Requirement (Pillar 1 — Adapt the requirement), "Starting, building or managing the container. The operator runs it."
3. `AGENTS.md` and the pipeline doctrine not edited; the skill's chip is in the "Any stage" band — FACT: tasks/TASK_GUIDE_T192.md:188 "| `AGENTS.md`, `docs/claude-md/pipeline-stages.md` | T193 |"
4. A row filled by another method is never overwritten, and a failed session still blocks: no session runs when all three rows are filled, else only open rows are written — RULE: tasks/TASK_GUIDE_T192.md § Edge Case Checklist and docs/prd/PRD_companion-scoring.md:75 "An easy-ui session that ran is binding: it must pass."
5. The skill count pins moved from 37 to 38 — FACT: tests/test_site_content.py:1128 "T173 AC12: the `Skills (N)` heading equals the number of skills/*/ folders."
6. No change log line on this branch (a parallel task edited the same count, and the gate refused the rebase; it was not worked around) — FACT: tests/test_site_changelog.py:27 "listed exactly once. A task finished later may be listed (any board task may) but need not be: the change"
7. `ux-evaluate` not run and the three UI rows are N/A (reviewer P2) — FACT: tasks/TASK_GUIDE_T192.md:213 "UI Evidence rows marked ☐ N/A with a justification — this task ships a skill and template text, not a UI component."
8. The session loop runs one ticket at a time, and takes only tickets no other session holds — RULE: docs/claude-md/tracks.md § Session tags
Checks: tests `python3 -m pytest tests/test_companion_scoring_skills.py` — 47 passed; full suite at `65652623` — 106 failed, 8554 passed, none new (see Evidence); reviews code-review — 2 P1 and 1 P2 found and fixed; security-review — no findings; Reviewer: T192 rounds 1 and 2 — PASS at `eb22da2a`; real run: two easy-ui sessions, one passed, one failed on the broken page (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A new skill trips six site and size pins; read the tool before you promise what it checks (T192, 2026-11-28)" (committed on main)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session f6741c04-3b1a-489a-b1d6-df402c88f012, commit d4c3170e14b954d1c3188228c672ae65f0cd12ad, log .claude/verify-runs/T192-d4c3170e14b9.log); not done: the change log line for this task; `skills/ux-evaluate/SKILL.md` still offers easy-ui for 375px, which it cannot drive; reviewer P3s (a partly filled unticked row, holes in the `requires_easy_ui` test probe)

Notes: both Advocate prompts named `tasks/TASK_GUIDE_T192.md`, against the `resolve-question` rule that they carry no guide path. The sensitive-path hook did not ask about 1 Bash call (a commit message matched `**/secrets/**`); it was logged in `sensitive-admin-ff1b8f65-f4e9-440f-8c8c-3256e277867a.jsonl`.
Closed: row moved to Done 2026-11-28 — auto verify pass (session f6741c04-3b1a-489a-b1d6-df402c88f012, commit d4c3170e14b954d1c3188228c672ae65f0cd12ad); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_companion_scoring_skills.py` (T192 section, AC 1-12 and the review findings). Red first: 13 failed before the skill existed, then `47 passed in 2.95s` |
| Verification command run | ☑ pass | at `eb22da2a`: `47 passed`; `-k "task_guide_template or ui_method"` `2 passed, 2427 deselected`; `validate.sh: PASS` |
| Negative cases hold | ☑ pass | AC 10 probes go red on a required-sounding sentence; reviewer mutations on a scratch copy turned the AC 1, 5, 6, 10 and 11 tests red; the broken-page session failed (Demonstration) |
| verify | ☑ pass | auto-run by hook, session f6741c04-3b1a-489a-b1d6-df402c88f012, commit d4c3170e14b954d1c3188228c672ae65f0cd12ad, log .claude/verify-runs/T192-d4c3170e14b9.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | the branch diff (8 files) plus the tests that read them; `lane: C2, FITS; unpredicted: site/docs.html, tasks/TASK_GUIDE_T192.md` |
| Full smoke suite still green (no regression) | ☑ pass | no new failure, not a green suite: at `65652623` `106 failed, 8554 passed, 7 skipped`; run alone in the task checkout 13 of them fail, 8 on unchanged main too and 5 read live parked reports and fail in the main checkout too; the reviewer's own two full runs at head and main gave identical failing names. The later commits were checked with the targeted tests only |
| **Companion score (easy-verifier)** | ☑ N/A | easy-verifier was not run in this session |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | this task ships a skill and template text, not a UI component (guide Completion Checklist); the site edits are a chip and counts, pinned by the site tests |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | same reason: no new or restyled UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | same reason: no layout change; no screenshot was taken for the site edits |

---

## Demonstration

**BEFORE**: captured 2026-11-28T08:42:57Z at `94357ab9`, before the first implementation commit:

```
"skills/ui-test": No such file or directory (os error 2)
$ grep -c 'easy-ui' templates/TASK_GUIDE_template.md
0
```

**AFTER**: two real sessions against the running easy-ui container, the site copied to a scratch folder and
served on `localhost:8791`, driven by the Supervisor with a small MCP client that follows the skill's call order
(the `ui_*` tools are not registered in this session). The broken page is the Supervisor's mutation of a scratch
copy (the hero `<h1>` replaced by `console.error("T192 mutation marker")`); the repo's page was not changed.

```
SC1  Session ca5f19a2-... ended (passed). ui_assert x4 passed, ui_check innerWidth 1280 x 720 passed
SC4  Session 2cb1bddd-... ended (failed). ui_assert "#hero h1 !== null" failed; failureScreenshotCount 1;
     issues include console "T192 mutation marker"
SC2  curl -s -m 5 http://localhost:8799/health -> curl rc=7 (a closed port stands in for a stopped container;
     the shared container was not stopped)
SC3  grep -c '^## UI / Design Acceptance Criteria' tasks/TASK_GUIDE_T192.md -> 0
```

Skip lines the skill gives for SC2 and SC3 (no row written):

```
ui-test skipped: the health check http://localhost:8765/health did not answer
ui-test skipped: the guide has no `## UI / Design Acceptance Criteria` section
```

Rows the skill gives for SC1 (an illustration; this task has no UI, so its own rows above stay N/A).
`<R>` = `/home/hungnguyenhuu/workspace/pets/hungnguyen111/easy-ui-mcp/reports`:

```
| UI: Visual regression | ☑ pass | easy-ui session PASSED; hero text and 5 sections asserted, 1 screenshot; not a visual diff; Browser problems: 10 entries, 5 font files that 404 (the scratch copy had no fonts/); report: <R>/session-20261128-084645-t192-sc1-site-index-ca5f19a2.html |
| UI: Design-system compliance | ☐ pass / ☐ fail / ☐ N/A | easy-ui session PASSED; design tokens NOT asserted, another method runs; report: <R>/session-20261128-084645-t192-sc1-site-index-ca5f19a2.html |
| UI: Responsiveness | ☐ pass / ☐ fail / ☐ N/A | easy-ui session PASSED, desktop only 1280x720, no sideways overflow; mobile and tablet NOT driven; report: <R>/session-20261128-084645-t192-sc1-site-index-ca5f19a2.html |
```

For SC4 each of the three rows reads `☑ fail`, names the failed condition, and cites
`<R>/session-20261128-084654-t192-sc4-broken-page-2cb1bddd.html`.

**DELTA**: a reviewer can fill the three UI design rows from one real browser run, and a failed run blocks the merge.

**WITNESS**: Supervisor, 2026-11-28 (session ff1b8f65).

---

## Reviewer findings

Fresh-context review of `main...65652623d5a7af57deab111947a66695152c0596`, code-review process plus security pass.
No fix was applied and nothing was committed: this section is the only edit.

Reviewer verdict: PASS

Counts: P0 none, P1 none, P2 three, P3 five.

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

1. **P2** (confidence 75) `skills/ui-test/SKILL.md:73` (with lines 21, 26 and 64). A failure from the setup can
   leave a binding `☑ fail` on correct code. The pre-check at line 21 runs `curl` on the host, so it passes when
   only the container cannot reach the URL (for example Docker Desktop with a wrong host). `ui_navigate` then
   fails, and line 64 writes `☑ fail`. Line 73 allows a second run only when the cause is "the app, or a harness
   error in your own condition". A wrong URL or a wrong action selector is neither.
   Action: widen the second cause to a harness error in your own session (condition, selector or URL).
2. **P2** (confidence 75) `skills/ui-test/SKILL.md:22` against lines 32 and 67. Line 22 calls a row open when its
   Notes start with `easy-ui session`. Line 67 tells another method to check mobile and tablet "in the same row".
   After that method ticks `☑ pass`, a later run still treats the row as its own and leaves or restores the Result
   unchecked. This conflicts with "Never overwrite a row that another method already filled". The error is on the
   safe side (the row blocks Done, not a merge).
   Action: a ticked row that also holds another method's result is closed.
3. **P2** (rule of `skills/code-review/SKILL.md`, UI files) `site/index.html:146`, `site/docs.html:3536`. The diff
   touches UI files and the guide has no UX criteria. `ux-evaluate` itself was not run. A targeted headless-Chrome
   check of the chip rows, main against head, at 375 and 1280 px showed no sideways overflow (document width 360
   at 375, 1265 at 1280) and the `ui-test` chip wraps cleanly. No code change is needed; the Supervisor may waive.

### P3 — Optional

1. **P3** security hardening, Low (confidence 75) `skills/ui-test/SKILL.md:56` and line 36. The skill copies
   Browser problems into Notes of a committed file. Failed-request text carries full URLs, and console text can
   print tokens. easy-ui also stores each `ui_fill` value in the session JSON (`src/server.ts`, `recordAction` for
   `ui_fill`). Action: add "use test data in `ui_fill`; never copy a token, password or query string into Notes".
2. **P3** (confidence 100) `skills/ui-test/SKILL.md:21`. `<url>` is unquoted in the `curl` command, so a URL with
   `&` or `?` is read by the shell. Action: write `'<url>'`. Related note: "local dev server only" (line 26) is a
   prompt rule with no check in code.
3. **P3** (confidence 100) `skills/ui-test/SKILL.md:48`. A `ui_wait_for` condition that throws fails at once, with
   no retry (checked in the running server's source, `waitForCondition`). `.textContent` on an element that is not
   rendered yet does this. Action: tell the caller to write wait conditions that cannot throw (`?.`).
4. **P3** (confidence 100) `tests/test_companion_scoring_skills.py:252` and line 348. `requires_easy_ui` skips any
   sentence that holds "optional" or "not required", and does not match "needs". Both probes returned `[]`:
   "easy-ui is required for UI tasks; screenshot diff is optional." and "Every UI task needs an easy-ui session
   before Done." Line 348 has trailing whitespace (`git diff --check`).
5. **P3** (confidence 100) `tasks/TASK_REVIEW_T192.md:64` (Demonstration, SC1 row). It says "Browser problems: 5
   font files 404". Report `ca5f19a2` holds 10 problems: 5 console 404 errors and 5 `requestfailed`
   `net::ERR_ABORTED` entries for the same fonts.

### Needs validation

None.

### Acceptance Criteria against the code

- AC1 met: frontmatter valid, 7500 bytes, `validate.sh: PASS`. A copy at 8193 bytes fails the AC1 test.
- AC2 met: `SKILL.md:16-18`. AC3 met: lines 19 and 24 (one skip line, no row written).
- AC4 met: line 38. It says "the report's only" where the AC says "the session's"; same meaning.
- AC5 met: lines 42-44. AC6 met: line 46. AC8 met: line 56. AC11 met: line 26.
- AC7 met: lines 62-67 (open rows only, viewport named). The responsiveness row stays unchecked on a passing
  desktop run: the debated decision in the guide's Questions Log, which the user still has to review.
- AC9 met: `templates/TASK_GUIDE_template.md:114,120,126,136`; every earlier method is kept and the C0 "Manual"
  rule is unchanged.
- AC10 met: no "required" claim in the skill or template; each section keeps another method.
- AC12 met: removing each AC5, AC6 and AC11 sentence, leaving easy-ui as the only method in any of the three
  template sections, or adding a "required" sentence each turned its test red (scratch copy).
- Entry point reachable: `Skill({ skill: "ui-test" })` at `templates/TASK_GUIDE_template.md:114`.

### Claims about the tool, checked on the running server

`/health` answered `{"status":"ok"}`. `tools/list` shows every `ui_*` tool the skill names and no viewport control.
The source of the running server's checkout confirms the default viewport, the three problem kinds, the cap of 50
and port 8765. The two demonstration reports exist: `ca5f19a2` passed, `2cb1bddd` failed on
`document.querySelector('#hero h1') !== null`. No browser session was run by this review.

### Security pass

No confirmed vulnerability. Rejected leads: (a) page or console text flips a gate row: the gate reads only the
Result cell (`.claude/hooks/pre_bash_block_unsafe_merge.py:831,930`) and the skill forbids `|` and extra lines;
(b) prompt injection from page text: `SKILL.md:11` marks it as data and no further tool-argument sink was shown.
Outside this diff: easy-ui's `app.listen(PORT)` names no host and runs with `network_mode: host` and no
authentication, so by Node's default other machines on the network may reach it. Not tested.

### Tests

- Guide verification command: 45 passed; 2 passed (2425 deselected); `validate.sh: PASS`.
- `python3 -m pytest tests/ .claude/hooks/tests` in two scratch clones: head 102 failed, 8558 passed, 7 skipped;
  main 102 failed, 8529 passed, 7 skipped. The two lists of failing test names are identical, so no new failure.
  The over-150-words and lost-text site failures print the same detail on both.
- `python3 scripts/gen_kit_explorer.py --check`: exit 0. Unreleased change log: 110 items, matches its heading.
- `lane: C2, 7 files, 341 lines, FITS; unpredicted: site/docs.html, site/index.html, tasks/TASK_GUIDE_T192.md, tests/test_stage_names.py`

### Notes for the Supervisor (not findings on this diff)

- The Evidence table is still empty; Hard-Stop Gate 5 needs the tests row before Done.
- SC2 was shown with a closed port (8799), not the skill's own URL with a stopped container.
- `tasks/TASK_GUIDE_T192.md` lines 117, 123 and 211 point to `TASK_REVIEW_T190.md`. That text predates this diff,
  and the Evidence reader still resolves to this file.

---

## Reviewer findings, round 2

Fresh-context review of `65652623..eb22da2a7c3cfecb46119b14a7b9bf6c4835aaa5` and of
`main...eb22da2a7c3cfecb46119b14a7b9bf6c4835aaa5`, code-review process plus security pass.
No fix was applied and nothing was committed: this section is the only edit.

Reviewer verdict: PASS

Counts: P0 none, P1 none, P2 one (carried from round 1), P3 three (two new, one carried).

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

1. **P2**, carried (round 1, P2 3) `site/index.html:146`, `site/docs.html`. The diff touches UI files, the guide
   has no UX criteria, `ux-evaluate` was not run, and no waiver is recorded. Since round 1 the pages changed only
   in two Explorer notes and one removed change log line. This round took no new screenshot. The Supervisor may
   waive.

### P3 — Optional

1. **P3**, new (confidence 75) `skills/ui-test/SKILL.md:22` against lines 62 and 73. A row can hold another
   method's partial evidence while still unticked. A failed session then ticks it `☑ fail` and keeps that evidence.
   By line 22 the row is now closed, because it does not "hold no other method's evidence". Line 73 still says to
   replace your own `☑ fail` after the fix. A strict reader leaves the old fail in place. The error is on the safe
   side (the merge stays blocked). Action: close a row only when another method set its Result, or added evidence
   after your tick.
2. **P3**, new (confidence 100) `site/docs.html:4045` (change log, Unreleased). `eb22da2a` removed the `ui-test`
   line, so the page now adds a skill that its change log does not list. No test fails for this (only the T344
   floor is enforced). Action: after this branch meets `main`, add the line after the `score` skill line and set
   the count to 111.
3. **P3**, carried (round 1, P3 4, confidence 100) `tests/test_companion_scoring_skills.py:252`. Both probes
   still return `[]`: "easy-ui is required for UI tasks; screenshot diff is optional." and "Every UI task needs an
   easy-ui session before Done." The trailing whitespace half of that finding is fixed.

### Needs validation

None.

### Round 1 findings

| Round 1 | State at `eb22da2a` |
|---------|---------------------|
| P2 1, setup failure stays binding | Fixed: `SKILL.md:73` names a condition, a selector or the URL |
| P2 2, own-row rule reopens another method's pass | Fixed: `SKILL.md:22`; one narrow side effect, new P3 1 |
| P2 3, `ux-evaluate` not run | Open, carried above |
| P3 1, secrets in Notes | Fixed: `SKILL.md:62` |
| P3 2, unquoted URL | Fixed: `SKILL.md:21` |
| P3 3, throwing wait condition | Fixed: `SKILL.md:46` |
| P3 4, probe holes and trailing whitespace | Whitespace fixed; probe holes open |
| P3 5, Browser problems count | Fixed in the Demonstration SC1 row |

### Acceptance Criteria at `eb22da2a`

AC1 to AC12 are met. `skills/ui-test/SKILL.md` is 7782 bytes (cap 8192) and `validate.sh` passes. The round 2 edits
keep every AC sentence: AC2 and AC3 at lines 16-24, AC4 to AC6 at lines 38-46, AC7 at lines 62-67, AC8 at line 56,
AC11 at line 26. The template diff for AC9 and AC10 did not change since round 1. AC12 tests pass.

### Security pass

No confirmed vulnerability. The round 2 edits add a no-secrets rule and quote the URL; they add no tool-argument
sink.

### Tests

- Targeted run (`tests/test_companion_scoring_skills.py tests/test_site_*.py tests/test_stage_names.py
  .claude/hooks/tests/test_vital_slice.py`): 2 failed, 349 passed. The two failures are the lost-text and
  150-word site tests. A scratch export of `main` fails both with the same printed detail.
- The three new or changed round 2 tests fail against the `65652623` skill text (3 failed, 44 passed).
- `python3 -m pytest tests/ -q -k "task_guide_template or ui_method"`: 2 passed, 2427 deselected.
- `sh scripts/validate.sh`: PASS. `gen_kit_explorer.py --check`: exit 0. `git diff --check main...eb22da2a`: clean.
- Combined tree (scratch export of `main` plus the branch diff, applied with `patch`): the patch applies with line
  offsets only, the Explorer check exits 0 and the change log reads 110 tasks. The targeted files plus
  `tests/test_t141_backup_origin_docs.py` give 17 failed, 336 passed. A scratch export of `main` gives the same 17
  failing names (17 failed, 311 passed). Both exports had no git history. The full suite was not run.
- `lane: C2, 7 files, 350 lines, FITS; unpredicted: site/docs.html, site/index.html, tasks/TASK_GUIDE_T192.md, tests/test_stage_names.py`

### Notes for the Supervisor (not findings on this diff)

- The Evidence table is still empty; Hard-Stop Gate 5 needs the tests row before Done.
