# TASK_REVIEW — T430: handoff skill

> Sibling of `tasks/TASK_GUIDE_T430.md`. Everything here is **filled by the reviewer at Stage
> 4/5** — it is deliberately NOT in the guide, because the implementing agent re-reads the guide on
> every turn and never fills these two sections.
>
> Consumers resolve each section **guide first, this file second** (`.claude/hooks/lib/guide_sections.py`):
> a legacy guide that still carries these sections inline keeps working unchanged, and a stray
> review file can never override an inline section.

---

<!-- Optional: the final report, only for a task run in auto mode (the user's `[auto]` or `[admin]` tag; with `[admin]`, the `Not done:` line names `merge (admin: after the auto verify pass)`,
`docs/claude-md/tracks.md` `## Auto mode`). To use it, copy the block below out of this comment, to this
place, and replace every <...>. Keep `Mode: auto` as its first line, exactly as written: T182's hook reads
it. Write it to this file before the run ends; the chat message is a copy, not the report. The same
block is the Supervisor's final chat message. It is not the `delivery-report` page and not
Evidence. A taste decision (what the user wants) also ends with the flag. Write `DEBATED` only when ≥2
Advocate `Agent` calls ran for that question, naming each Advocate's option. A decision with no Advocates is
labelled `RULE`, `FACT` or `SAFER OPTION`, never `DEBATED`. A decision flagged `⚠ decided for you` is a choice, and is never labelled `FACT`. A
safety action a rule requires (for example the backup before a delete) is `RULE` without the flag.
At Risk Medium or High, a `RULE:` counts only when it names a written rule (`path:line`,
`path § <heading>`, or `docs/claude-md/tracks.md` `### <section>`), and a `FACT:` needs a Citation
(`path:line "quoted text"`); without one it is a choice and must be `DEBATED`. Good: `2. backed up the CSV
— RULE: `docs/claude-md/tracks.md` `### Stops that stay``. Bad: `1. kept recurring.csv — RULE: Surgical Changes`.
`Memory:` records the diff-driven memory pass you run before you stop: each entry written, or `nothing new`.
After an auto verify pass the hook, never you, adds `Closed: row moved to Done <date> — …` and moves the row,
or adds `Paused: done not moved — <reason>`. It moves the row only when this block holds `Mode: auto`, a
numbered decision, `Checks:`, `Memory:`, the `Not done:` auto verify slot with its result, and `Not done:`
naming the merge — no `<...>` left (`docs/claude-md/tracks.md` `### Auto close-out`).
With `/verify (yours)`, your pass goes in the `verify` row below: Result `☑ pass`, Notes `/verify by the user, session <id>, commit <sha>`.

## Auto decisions

Mode: auto
1. <what was decided> — RULE: <the rule>
2. <what was decided> — FACT: <path>:<line> "<quoted text>"
3. <what was decided> — DEBATED: <option> (Advocate 1: <its proposal>; Advocate 2: <its proposal>) ⚠ decided for you — please review
4. <what was decided> — SAFER OPTION: <why> ⚠ decided for you — please review
Paused: <only when a stop that stays paused the task: which one, and why>
Checks: tests `<command>` — <result>; reviews <skill — result>; real run `<command>` — printed `<what it printed>` (auto-checked, not /verify)
Memory: <each entry the memory pass wrote, as `file — entry` | nothing new>
Not done: merge (yours); <auto verify: running (T182) | auto verify: <result> | /verify (yours), with [admin] only after the one retry also ended blocked>

-->

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t430_handoff.py`: AC1-AC5 tests (user-only front matter, seven sections in order, pointers and relayed-approval rule, path outside the repo and no secrets, source credit); pins `tests/test_stage_names.py`, `tests/test_claude_md_slim.py`, `.claude/hooks/tests/test_agent_guide_dedup.py` repointed |
| Verification command run | ☑ pass | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_agent_guide_dedup.py tests/test_t429_wait_what.py tests/test_t430_handoff.py tests/test_claude_md_slim.py tests/test_stage_names.py tests/test_site_content.py tests/test_plugin_names.py .claude/hooks/tests/test_skill_spec_conformance.py tests/test_t356_middle_track.py` → `520 passed in 18.80s` (3a3dbf5c) |
| Negative cases hold | ☑ pass | red `5 failed in 0.04s` before the skill (implementer); pin `test_agent_guide_dedup` `1 failed, 33 passed` at 744d8726, green at 3a3dbf5c |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☑ N/A | optional `score` skill not run for this task |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI component: a SKILL.md text file; the site pages change only by the generator (`gen_kit_explorer.py --check` rc 0) |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI component: a SKILL.md text file; the site pages change only by the generator (`gen_kit_explorer.py --check` rc 0) |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI component: a SKILL.md text file; the site pages change only by the generator (`gen_kit_explorer.py --check` rc 0) |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: commit 47de94c1 (T429 head, no handoff skill): `python3 -m pytest -q -p no:cacheprovider tests/test_t430_handoff.py` → `5 failed in 0.04s` (FileNotFoundError: skills/handoff/SKILL.md); 40 skills

**AFTER**: commit 3a3dbf5c: the same command → `5 passed`; with the pin tests `520 passed in 18.80s`; 41 skills, `handoff` in AGENTS.md Cross-cutting and on the site

**DELTA**: a user moving work to another session types /handoff and gets one document outside the repo with the goal, the work in flight, decisions in the owner's own words, what waits on the owner, the next step and what to re-check, pointing at sources instead of copying them

**WITNESS**: [who ran it and when — derived from `memory/event-trace/Txxx.jsonl`, never the
implementing agent alone]
