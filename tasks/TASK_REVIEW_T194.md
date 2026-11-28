# TASK_REVIEW — T194: The site says the kit can call two companion servers and requires neither

> Sibling of `tasks/TASK_GUIDE_T194.md`.

## Auto decisions

Mode: auto
1. The change goes in `site/docs.html`, not `site/index.html` as the guide predicts: `#mcps` moved there after the guide was written — FACT: tests/test_site_content.py:774 "re.search(r'<section id=\"mcps\">(.*?)</section>', _page_text(), re.DOTALL)"
2. The section now holds four companion cards, so the lead says the kit can call two of them, and the other two cards do not change — RULE: `tasks/TASK_GUIDE_T194.md` § Requirement (Pillar 1 — Adapt the requirement)
3. What the kit does with each of the two servers goes in the card's lead paragraph, not in a new highlight: the easy-ui card already holds five highlights, the most the guide allows — RULE: `tasks/TASK_GUIDE_T194.md` § Acceptance Criteria (row 9)
4. The copy makes no claim that a failed result blocks a merge: T390 on the board records a gap there — SAFER OPTION: say only what the kit calls and which row it writes ⚠ decided for you — please review
5. The page's first-load word budget left 4 words of room, so the lead is terse and the two skill lines sit in the cards' fold-outs, not in the card leads — RULE: `tests/test_site_visual_first.py` § AC 4: the reading budget (the ratchet) ⚠ decided for you — please review
6. No change log line was added: the guide limits the page edit to `#mcps` — RULE: `tasks/TASK_GUIDE_T194.md` § Files Must NOT Touch
7. The guide names `tasks/TASK_REVIEW_T192.md` for evidence; this file is used instead — RULE: `templates/TASK_REVIEW_template.md` § TASK_REVIEW — T[NNN]: [Short Title]
Checks: tests `python3 -m pytest tests/test_site_content.py -q` — `159 passed`; `sh scripts/validate.sh` — `PASS`; real run: headless Chrome render at 375, 768 and 1280 px, no overflow (auto-checked, not /verify)
Memory: <filled before the run ends>
Not done: merge (admin: after the auto verify pass); auto verify: running (T182)

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_site_content.py` (`test_t194_*`, re-based `HONESTY_PATTERNS`), red before the change: `3 failed, 20 passed`; after: `159 passed in 0.98s` |
| Verification command run | ☑ pass | `python3 -m pytest tests/test_site_content.py -q && sh scripts/validate.sh` → `159 passed in 0.98s` / `validate.sh: PASS` |
| Negative cases hold | ☑ pass | one run per mutation of `site/docs.html`, page restored after: M1 ships with → `1 failed, 158 passed`; M2 is required → `1 failed, 158 passed`; M3 delete "requires neither" → `1 failed, 158 passed`; M4 verifier repo link removed → `2 failed, 157 passed`; M4b ui repo link removed → `1 failed, 158 passed` |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `site/docs.html` `#mcps`, `tests/test_site_content.py`, `tests/test_site_story.py` (one listed rewording); the other tests that read `docs.html` were run, not changed |
| Full smoke suite still green (no regression) | ☑ pass | site, companion and docs tests: `382 passed, 2 failed`; the 2 failures (`repository-layout` words and lost texts) fail the same way on `main` at `54425536`. Ten other files that read `docs.html`: `190 passed`. The whole suite was not run (it fails about 100 tests on `main`, T385) |
| **Companion score (easy-verifier)** | ☑ N/A | optional tool, not run: a one-paragraph copy change |
| **UI: Visual regression (diff or verdict pasted)** | ☑ pass | `ui-test` skipped: the `ui_*` tools are not in this session. Headless Chrome screenshots before (`main`) and after at 375, 768 and 1280 px, read by the Supervisor: only the section lead and one new line in two fold-outs differ; cards, links and layout unchanged (card left edges and widths identical at all three widths) |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ pass | computed style, headless Chrome: section lead `rgb(220, 224, 221) | IBM Plex Sans | 15px | 400 | margin-bottom 12px` equals `#memory-system` lead; new fold-out line `rgb(220, 224, 221) | IBM Plex Sans | 14px | 400` equals the sibling `<li>`; no CSS or hex value added |
| **UI: Responsiveness at target viewports** | ☑ pass | 375 / 768 / 1280 px: `scrollWidth` equals `clientWidth` (375, 768, 1280), 0 elements past the right edge, 0 clipped `p`/`li` in `#mcps` |

---

## Demonstration

**BEFORE**: verbatim prior content of the `#mcps` lead in `site/docs.html` at `54425536`:

> Four separate companion tools, not part of this kit: MCP servers to run alongside it. Your Supervisor offers them at Stage 1 (<code>companion-setup</code>); skip is the default, and the kit installs none.

**AFTER**: verbatim new lead:

> Four separate companion tools, not part of this kit. The kit installs none, can call two (verifier, UI) via optional Stage 4 skills, requires neither. Supervisor offers all at Stage 1 (<code>companion-setup</code>), skippable.

and in two fold-outs: "The optional <code>score</code> skill can call it and write a Companion score row." / "The optional <code>ui-test</code> skill can call it and fill the three UI design review rows."

**DELTA**: a reader of the docs page now learns that the kit can call two of the companion servers, which skill does it, and that neither is required.

**WITNESS**: the Supervisor (session 422dfebf, 2026-11-29); test runs in `memory/event-trace/T194.jsonl`; independent check by the `Reviewer: T194` spawn and the auto verify run.
