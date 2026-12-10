# TASK_REVIEW — T194: The site says the kit can call two companion servers and requires neither

> Sibling of `tasks/TASK_GUIDE_T194.md`.

## Auto decisions

Mode: auto
1. The change goes in `site/docs.html`, not `site/index.html` as the guide predicts: `#mcps` moved there after the guide was written — FACT: tests/test_site_content.py:774 "re.search(r'<section id=\"mcps\">(.*?)</section>', _page_text(), re.DOTALL)"
2. The section now holds four companion cards, so the lead says the kit can call two of them, and the other two cards do not change — RULE: `tasks/TASK_GUIDE_T194.md` § Requirement (Pillar 1 — Adapt the requirement)
3. What the kit does with each of the two servers goes in one paragraph per card, not in a new highlight: the easy-ui card already holds five highlights, the most the guide allows — RULE: `tasks/TASK_GUIDE_T194.md` § Acceptance Criteria (row 9)
4. The copy makes no claim that a failed result blocks a merge: T390 on the board records a gap there — SAFER OPTION: say only what the kit calls and which row it writes ⚠ decided for you — please review
5. The page's first-load word budget left 4 words of room, so the lead is terse and the two skill lines sit in the cards' fold-outs, not in the card leads — RULE: `tests/test_site_visual_first.py` § AC 4: the reading budget (the ratchet) ⚠ decided for you — please review
6. No change log line was added: the guide limits the page edit to `#mcps` — RULE: `tasks/TASK_GUIDE_T194.md` § Files Must NOT Touch
7. The guide names `tasks/TASK_REVIEW_T192.md` for evidence; this file is used instead — RULE: `templates/TASK_REVIEW_template.md` § TASK_REVIEW — T[NNN]: [Short Title]
8. Review round 1 passed with one P2 and four P3 suggestions; none is applied, because a change would need a second review round for no failed criterion. P2: the easy-memory card does not say sub-agents call it (the guide asks for two servers) — SAFER OPTION: leave the reviewed commit as it is and list the follow-ups ⚠ decided for you — please review
Checks: tests `python3 -m pytest tests/test_site_content.py -q` — `159 passed`; `sh scripts/validate.sh` — `PASS`; real run: headless Chrome render at 375, 768 and 1280 px, no overflow; reviews `Reviewer: T194` round 1 PASS at `1682068d` (P0 0, P1 0, P2 1, P3 4), `code-review` Phase 4: no P0/P1 fix to apply (auto-checked, not /verify)
Memory: `memory/learnings.md` — "T194: the docs page has a first-load word budget" and "an angle-bracket tag in an evidence cell reads as a placeholder" (written on main)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 5a2ada2c-d35e-4341-bdcf-ccbeb18c8fa6, commit 2caf1b4ca5a13f0711d66bc060a7dd098f9a1080, log .claude/verify-runs/T194-2caf1b4ca5a1.log)
Paused: done not moved — Gate 6: the `UI: Design-system compliance` row has no evidence

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_site_content.py` (`test_t194_*`, re-based `HONESTY_PATTERNS`), red before the change: `3 failed, 20 passed`; after: `159 passed in 0.98s` |
| Verification command run | ☑ pass | `python3 -m pytest tests/test_site_content.py -q && sh scripts/validate.sh` → `159 passed in 0.98s` / `validate.sh: PASS` |
| Negative cases hold | ☑ pass | one run per mutation of `site/docs.html`, page restored after: M1 ships with → `1 failed, 158 passed`; M2 is required → `1 failed, 158 passed`; M3 delete "requires neither" → `1 failed, 158 passed`; M4 verifier repo link removed → `2 failed, 157 passed`; M4b ui repo link removed → `1 failed, 158 passed` |
| verify | ☑ pass | auto-run by hook, session 5a2ada2c-d35e-4341-bdcf-ccbeb18c8fa6, commit 2caf1b4ca5a13f0711d66bc060a7dd098f9a1080, log .claude/verify-runs/T194-2caf1b4ca5a1.log — pass; done not moved: Gate 6: the `UI: Design-system compliance` row has no evidence |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `site/docs.html` `#mcps`, `tests/test_site_content.py`, `tests/test_site_story.py` (one listed rewording); the other tests that read `docs.html` were run, not changed |
| Full smoke suite still green (no regression) | ☑ pass | site, companion and docs tests: `382 passed, 2 failed`; the 2 failures (`repository-layout` words and lost texts) fail the same way on `main` at `54425536`. Ten other files that read `docs.html`: `190 passed`. The whole suite was not run (it fails about 100 tests on `main`, T385) |
| **Companion score (easy-verifier)** | ☑ N/A | optional tool, not run: a one-paragraph copy change |
| **UI: Visual regression (diff or verdict pasted)** | ☑ pass | `ui-test` skipped: the `ui_*` tools are not in this session. Headless Chrome screenshots before (`main`) and after at 375, 768 and 1280 px, read by the Supervisor: only the section lead and one new line in two fold-outs differ; cards, links and layout unchanged (card left edges and widths identical at all three widths) |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ pass | computed style, headless Chrome: section lead `rgb(220, 224, 221), IBM Plex Sans, 15px, 400, margin-bottom 12px` equals `#memory-system` lead; new fold-out line `rgb(220, 224, 221), IBM Plex Sans, 14px, 400` equals the sibling list item; no CSS or hex value added |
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

## Review round 1

Reviewer: T194, fresh context, commit `1682068dc18ee631e3dd5893ac35647f6c01355e`, diff `main...` that commit (merge base `54425536`).

**Verdict: PASS** (P0 0, P1 0, P2 1, P3 4). No fix applied.

Lane: `lane: C1, 4 files, 90 lines, FITS; unpredicted: tasks/TASK_GUIDE_T194.md` (the guide's own file, no concern). Entry point `id="mcps"`: found.

Checks run by the reviewer:
- `tests/test_site_content.py` + `tests/test_site_story.py`: `1 failed, 211 passed`. `sh scripts/validate.sh`: `PASS`.
- All test files that name `docs.html`: `2 failed, 507 passed`. A clean export of `54425536` fails the same two tests (story lost texts, with 2 `repository-layout` texts; the 150-word budget), so neither comes from this diff.
- Mutations, in a scratch export, `tests/test_site_content.py`: M1 `1 failed, 158 passed`; M2 `1 failed, 158 passed`; M3 `1 failed, 158 passed`; M4 verifier repo link `2 failed, 157 passed`; M4 ui repo link `1 failed, 158 passed`.
- UI rows: the screenshots and computed styles were not re-run.

| AC | Result | Evidence |
|----|--------|----------|
| 1 | pass | lead states "can call two (verifier, UI) via optional Stage 4 skills, requires neither" and "The kit installs none" |
| 2 | pass | "separate" and "companion" stay in the lead |
| 3 | pass | `HONESTY_PATTERNS` catches ships with, bundles, installs, requires; allows the true sentences (see P3) |
| 4-7 | pass | M1 to M4 above |
| 8 | pass | `id="verifier"` and all links unchanged, with `target` and `rel` |
| 9 | pass | one added line per called card, in the fold-out as a `<p>`; `<li>` counts unchanged |
| 10 | pass | no test removed; the T135/T165/T168 tests pass |

Truth against the shipped skills: `skills/score/SKILL.md` is optional, Stage 4, calls easy-verifier (MCP or CLI) and writes the Companion score row. `skills/ui-test/SKILL.md` is optional, calls easy-ui and writes the three UI design Evidence rows. `companion-setup` installs nothing and skip is the default. No false statement found; the gaps are below.

## P0 — Must Fix
None.

## P1 — Should Fix
None.

## P2 — Recommended
| File | Line | Finding | Confidence | Action |
|------|------|---------|------------|--------|
| `site/docs.html` | 3941 | The kit also calls a third companion: the four `agents/*.md` guides allow and instruct `memory_search` / `memory_read` (easy-memory), skipped if absent. "can call two (verifier, UI) via optional Stage 4 skills" is true for Stage 4 skills, but a reader can conclude the kit calls only two. The easy-memory card does not say the kit calls it. The guide predates this and asks for "two". | 75 | Follow-up task: say on the easy-memory card that sub-agents search it when it is present. |

## P3 — Optional
| File | Line | Finding | Confidence | Action |
|------|------|---------|------------|--------|
| `tests/test_site_content.py` | 829 | Looser than needed: `You must install easy-ui-mcp. The kit needs both.` inserted in `#mcps` leaves `159 passed`. The old phrase `the kit uses` is also no longer caught. AC 3's four claim types are covered. | 100 | Add patterns for `must install` and `kit needs` if wanted. |
| `site/docs.html` | 3941 | "Supervisor offers all at Stage 1": `companion-setup` lists all four, but the two private ones are "not a choice" (`needs repo access`). The old text also said "offers them". The terse lead also drops an article. | 75 | "lists all" when the word budget allows. |
| `site/docs.html` | 3979 | "fill the three UI design review rows": the skill writes only open rows and can leave one unticked (responsiveness). The kit's term is "UI design Evidence rows". The skill also runs at Stage 5, while the lead says Stage 4 skills (`pipeline-stages.md` lists it at Stage 4). | 75 | "write to the UI design rows". |
| `tasks/TASK_GUIDE_T194.md` | 186 | `Files to Change` still lists `site/index.html`, and the Evidence pointer still names `TASK_REVIEW_T192.md`. | 100 | None needed; recorded in Auto decisions 1 and 7. |

## Needs validation
None.
