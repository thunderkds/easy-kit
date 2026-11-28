# TASK_REVIEW — T192: `ui-test` skill — a real browser run fills the three UI design rows

> Sibling of `tasks/TASK_GUIDE_T192.md`. Filled by the Supervisor at Stage 4/5.

---

## Auto decisions

Mode: auto
Memory: nothing new yet (task in progress; the diff-driven pass runs before the task closes)

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | |
| Verification command run | ☐ pass / ☐ fail | |
| Negative cases hold | ☐ pass / ☐ fail | |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☐ N/A | |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☐ N/A | |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☐ N/A | |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☐ N/A | |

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
