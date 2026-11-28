# TASK_REVIEW — T194: The site says the kit can call two companion servers and requires neither

> Sibling of `tasks/TASK_GUIDE_T194.md`.

## Auto decisions

Mode: auto
1. The change goes in `site/docs.html`, not `site/index.html` as the guide predicts: `#mcps` moved there after the guide was written — FACT: tests/test_site_content.py:774 "re.search(r'<section id=\"mcps\">(.*?)</section>', _page_text(), re.DOTALL)"
2. The section now holds four companion cards, so the lead says the kit can call two of them, and the other two cards do not change — RULE: `tasks/TASK_GUIDE_T194.md` § Requirement (Pillar 1 — Adapt the requirement)
3. What the kit does with each of the two servers goes in the card's lead paragraph, not in a new highlight: the easy-ui card already holds five highlights, the most the guide allows — RULE: `tasks/TASK_GUIDE_T194.md` § Acceptance Criteria (row 9)
4. The copy makes no claim that a failed result blocks a merge: T390 on the board records a gap there — SAFER OPTION: say only what the kit calls and which row it writes ⚠ decided for you — please review
5. The guide names `tasks/TASK_REVIEW_T192.md` for evidence; this file is used instead — RULE: `templates/TASK_REVIEW_template.md` § TASK_REVIEW — T[NNN]: [Short Title]
Checks: <filled before Ready for Review>
Memory: <filled before the run ends>
Not done: merge (admin: after the auto verify pass); auto verify: running (T182)

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | [test file path(s) — required before Done] |
| Verification command run | ☐ pass / ☐ fail | [paste actual output] |
| Negative cases hold | ☐ pass / ☐ fail | [paste the red run] |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☐ N/A | [score row] |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☐ N/A | [screenshot path or LLM verdict — required for UI tasks, Hard-Stop Gate 6] |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☐ N/A | [method used + output] |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☐ N/A | [viewports tested, any overflow findings] |

---

## Demonstration

**BEFORE**: verbatim prior content of the `#mcps` lead in `site/docs.html` at `54425536`:

> Four separate companion tools, not part of this kit: MCP servers to run alongside it. Your Supervisor offers them at Stage 1 (<code>companion-setup</code>); skip is the default, and the kit installs none.

**AFTER**: <filled after the change>

**DELTA**: <filled after the change>

**WITNESS**: <filled before Ready for Review>
