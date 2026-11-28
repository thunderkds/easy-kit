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
| UI: Visual regression | ☑ pass | easy-ui session PASSED; hero text and 5 sections asserted, 1 screenshot; not a visual diff; Browser problems: 5 font files 404 (the scratch copy had no fonts/); report: <R>/session-20261128-084645-t192-sc1-site-index-ca5f19a2.html |
| UI: Design-system compliance | ☐ pass / ☐ fail / ☐ N/A | easy-ui session PASSED; design tokens NOT asserted, another method runs; report: <R>/session-20261128-084645-t192-sc1-site-index-ca5f19a2.html |
| UI: Responsiveness | ☐ pass / ☐ fail / ☐ N/A | easy-ui session PASSED, desktop only 1280x720, no sideways overflow; mobile and tablet NOT driven; report: <R>/session-20261128-084645-t192-sc1-site-index-ca5f19a2.html |
```

For SC4 each of the three rows reads `☑ fail`, names the failed condition, and cites
`<R>/session-20261128-084654-t192-sc4-broken-page-2cb1bddd.html`.

**DELTA**: a reviewer can fill the three UI design rows from one real browser run, and a failed run blocks the merge.

**WITNESS**: Supervisor, 2026-11-28 (session ff1b8f65).
