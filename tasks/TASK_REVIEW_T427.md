# TASK_REVIEW — T427: delivery-report shows the technical condition, by requirement, from a real run

> Sibling of `tasks/TASK_GUIDE_T427.md`. Everything here is **filled by the reviewer at Stage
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
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t427_delivery_report_run.py`: `test_ac1_ac2_requirements_rows_name_tests_and_results` (AC1, AC2), `test_ac3_*` (AC3), `test_ac4_no_command_and_no_readiness_command_says_so` (AC4), `test_ac5_*` (AC5), `test_ac6_*` (AC6), `test_ac7_command_output_and_criteria_are_escaped` (AC7), plus round 2-3 `test_p1_*`, `test_p2_*`, `test_p3_*`, `test_r3_*`. At 5121b190: `21 passed` in that file |
| Verification command run | ☑ pass | `python3 -m pytest -q -p no:cacheprovider tests/test_t427_delivery_report_run.py .claude/hooks/tests/test_delivery_report_render.py tests/test_plugin_names.py tests/test_t356_middle_track.py` → `67 passed in 20.30s` (5121b190) |
| Negative cases hold | ☑ pass | red runs before each fix: `10 failed` (d51943fc, renderer unchanged), `8 failed, 12 passed` (89b73661, round-2 tests on 820b870c), `1 failed, 20 deselected` (round-3 pin-row test on 29a0f057); round-3 reviewer confirmed the pin-row test fails against the 29a0f057 renderer |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | three fresh reviewers on `upgrading...<head>`: round 1 FAIL (3 P1), round 2 FAIL (1 P1), round 3 PASS at 2b572d46 (0 P0-P2). After round 3 only the test file moved (5121b190, same content) |
| Full smoke suite still green (no regression) | ☑ pass | `tests/` + `.claude/hooks/tests/` at 2b572d46: `5 failed, 10243 passed, 8 skipped`. Rerun of the 5 on `upgrading` (d1dd834a) and on T427: `test_subagent_sandbox_profile::test_sc5` and `test_kanban_section_parsing::...real_current_board` fail on both (pre-existing: machine settings, live board); `test_auto_verify::test_t203_ac3...[start]` and `test_t372...::test_ac4...` pass on rerun (flaky); `test_t356_middle_track::test_ac6` was T427's (test file under `.claude/hooks/`), fixed by moving it to `tests/` (5121b190) → passes |
| **Companion score (easy-verifier)** | ☑ N/A | optional `score` skill not run for this task |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI component: a static HTML report from a script; template keeps the shared report tokens (pinned by existing tests) |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI component: a static HTML report from a script; template keeps the shared report tokens (pinned by existing tests) |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI component: a static HTML report from a script; template keeps the shared report tokens (pinned by existing tests) |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: 2026-12-16T17:57:17+07:00, worktree `wt-T427`, commit `d51943fc` (tests only, renderer unchanged): `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t427_delivery_report_run.py` → `10 failed in 0.36s`. Also before: `render.py T412 tasks/TASK_GUIDE_T412.md feat/t412 <dir>` crashed with `FileNotFoundError: ... 'delivery-report_feat/t412_20261216T100515.html'`.

**AFTER**: commit `820b870c`: the same command → `10 passed`; with the existing renderer and plugin tests `48 passed in 21.13s`. Real run against the main checkout for T412 (`render.py T412 tasks/TASK_GUIDE_T412.md feat/t412-publish-mirror-empty <dir>`): exit 0, file `delivery-report_feat-t412-publish-mirror-empty_<ts>.html`; Requirements `3 of 4 criteria pass · 0 fail · 0 not run · 1 no test mapped`; Run `2 of 2 command lines exit 0` (`45 passed in 1.79s`, `23 passed, 0 failed`).

**Scope note (owner to see)**: AC2 maps a test by `ac<N>` in its name only when the test is in the task's own test files (the `New test(s)` Evidence row, or the File column of `## Files to Change`, `Pre-existing pin tests` row left out). Without that limit an older task's `test_ac3_...` run by the same command gave a false pass (round-1 and round-2 reviewer P1). A task file named only in the Verification Command reads `no test mapped`: a visible gap, never a false pass. Left as P3: `TestHTTPAc5` (acronym before `Ac`) does not map; a test named in the Evidence row maps by base name from any file.

**DELTA**: a reviewer sees, per acceptance criterion, which tests cover it and whether they passed in a run the report made itself, and every gap (no test mapped, not run, failed) is shown, not hidden.

**WITNESS**: [who ran it and when — derived from `memory/event-trace/Txxx.jsonl`, never the
implementing agent alone]
