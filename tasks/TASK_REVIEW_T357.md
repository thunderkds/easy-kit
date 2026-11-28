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
Paused: auto-mode check failed — no `Memory:` line in the report — run the memory pass before you stop and record it there (each entry written, or `Memory: nothing new`); extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode) [report 89fa885c6424]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | `tests/test_t357_start_page.py`. Red before the page existed: "5 failed in 0.11s" (FileNotFoundError site/start.html). Now: "5 passed in 0.02s" |
| Verification command run | ☐ pass / ☐ fail | Not ticked: exit is non-zero because of 2 failures that also happen without this change (`git stash push -u`, same command minus the new test: "2 failed, 230 passed"). Output now: FAILED tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs<br>FAILED tests/test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load<br>2 failed, 235 passed in 0.85s |
| Negative cases hold | ☑ pass / ☐ fail | Mutation: a sixth `<section id="sixth">` added to start.html (`git diff --no-index --stat`: "1 file changed, 4 insertions(+)") gave "FAILED tests/test_t357_start_page.py::test_ac1_ac2_exactly_the_five_topic_sections_in_order ... 1 failed, 4 passed"; page restored |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Not ticked: `python3 -m pytest tests -q` with the change: "90 failed, 2314 passed"; with the change stashed (`-u`): "90 failed, 2309 passed" (difference: the 5 new tests; counts compared, not the failure names). `.claude/hooks/tests/` not run |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☑ N/A | Neither companion tool was run by the implementer |
| **UI: Visual regression (diff or verdict pasted)** | ☑ pass / ☐ fail / ☐ N/A | LLM vision on `/tmp/claude-1000/-home-hungnguyenhuu-workspace-pets-personal-agentic-claude/13cedc16-9cb4-42cd-a225-3e139e05d864/scratchpad/t357-shots/start-375.png`, `start-768.png`, `start-1280.png`, `start-fold-1280.png` against `docs-fold-1280.png`: same header, mint eyebrow, h1/h2, lead, secondary buttons (start has no sidebar, as the story page). `index-375/768/1280.png`: the only addition seen is the "New here? Start with five basics" button below "Go deeper" |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ pass / ☐ fail / ☐ N/A | start.html has no `<style>` and no `style=` (asserted by test_ac5); it and the new index.html link use only existing theme.css classes (content, story, hero, eyebrow, lead, btn, btn-secondary); theme.css unchanged; test_no_hex_colour_and_no_third_party_asset passes for index/docs |
| **UI: Responsiveness at target viewports** | ☑ pass / ☐ fail / ☐ N/A | Headless Chrome, page in an iframe of the target width: start and index at 375: clientWidth=360 scrollWidth=360; 768: 753/753; 1280: 1265/1265 (15px is the scrollbar). tap_probe at 375 on start.html: "0 under 44px"; new index link 243x44 at 375 |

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
