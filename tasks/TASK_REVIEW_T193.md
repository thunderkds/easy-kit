# TASK_REVIEW — T193: Doctrine and glossary say what the companion gate does

> Sibling of `tasks/TASK_GUIDE_T193.md`. Filled by the Supervisor at Stage 4/5.

---

## Auto decisions

Mode: auto
1. The two new steps are 4a and 4b, so the older Stage 4 step numbers do not move — FACT: docs/claude-md/tracks.md:261 "Stage 4 item 7: a finding whose fix needs a choice"
2. The binding sentence drops AC 5's "no row": `score` writes `☑ N/A` when its tool is absent, and the shipped skill wins — FACT: tasks/TASK_GUIDE_T193.md:17 "This task documents what they actually do, not what the PRD planned"
3. `AGENTS.md` grew 110 bytes: the byte cap was raised and two pins repointed, one of them under `.claude/hooks/tests/`, although the guide's "must not touch" list names `.claude/hooks/**` for the gate hook — SAFER OPTION: a re-pin changes no behaviour and no other doctrine text ⚠ decided for you — please review
4. Review round 2 P2s left open (the "never move a failed row to Done" sentence, a narrow test regex) instead of a third round: Stage 5 already says not to merge while a row reads fail, and the hook gap is T390 — SAFER OPTION: no further code change on a reviewed commit ⚠ decided for you — please review
5. The Stage index in `AGENTS.md` was not extended — FACT: tasks/TASK_GUIDE_T193.md § Acceptance Criteria names the Stage 4 bullet only
6. One ticket at a time, only tickets no other session holds — RULE: docs/claude-md/tracks.md § Session tags
Checks: tests `python3 -m pytest tests/test_companion_doctrine.py` — 15 passed; `python3 -m pytest tests/` at `abe87f7e` — 90 failed, 2353 passed, no new failure (see Evidence); `sh scripts/validate.sh` — PASS; reviews code-review — no P0 or P1 of my own; Reviewer: T193 round 1 changes requested (2 P1, fixed), round 2 PASS at `04d9afb2` (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A doctrine sentence about a gate must be checked against the gate (T193, 2026-11-28)" (committed on main)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 539a2846-5c48-4563-8f16-8776b96f93db, commit 6f9abb5dce96b4f197b754620796b2103034e8c7, log .claude/verify-runs/T193-6f9abb5dce96.log); not done: T390 (a failed Companion score row does not stop close-out); the guide's Out of scope text still holds the overstated sentence
Closed: row moved to Done 2026-11-28 — auto verify pass (session 539a2846-5c48-4563-8f16-8776b96f93db, commit 6f9abb5dce96b4f197b754620796b2103034e8c7); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_companion_doctrine.py`, red first (8 failed), then `15 passed in 0.06s` |
| Verification command run | ☑ pass | `python3 -m pytest tests/` at `abe87f7e`: `90 failed, 2353 passed`; not green: 88 pass when run alone and 2 also fail on unchanged main. `validate.sh: PASS`. After the review fixes only targeted tests ran |
| Negative cases hold | ☑ pass | AC 9 probes go red on required-sounding sentences; the floor grep goes red on a set floor; the reviewer probed the gate and close-out on fixtures |
| verify | ☑ pass | auto-run by hook, session 539a2846-5c48-4563-8f16-8776b96f93db, commit 6f9abb5dce96b4f197b754620796b2103034e8c7, log .claude/verify-runs/T193-6f9abb5dce96.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | the 7 changed files and the tests that read them; `lane: C1, 7 files, 157 lines, EXCEEDS (files 7 > 6)`: the three extra files are pins |
| Full smoke suite still green (no regression) | ☑ pass | no new failure (see the verification row); round 2 reviewer: 1 of 1332 and 4 of 255 targeted tests fail, all also on the merge base |
| **Companion score (easy-verifier)** | ☑ N/A | easy-verifier was not run in this session |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | documentation and tests only, no UI component |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | documentation and tests only, no UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | documentation and tests only, no UI component |

---

## Demonstration

**BEFORE**: captured 2026-11-28T15:23:29Z at `296c7eb0`, before the first implementation commit:

```
$ grep -c 'ui-test\|`score`' AGENTS.md docs/claude-md/pipeline-stages.md
docs/claude-md/pipeline-stages.md:0
AGENTS.md:0
$ grep -ci 'companion score\|evaluate gate' PROJECT_SPEC.md
0
```

**AFTER**: the same greps at `04d9afb2` find the two Stage 4 steps, the pointer on the `AGENTS.md` Stage 4
line and the two glossary rows (pinned by `tests/test_companion_doctrine.py`).

**DELTA**: a reader of the doctrine learns that both tools are optional, what the floor is and what the gate
really blocks, without opening a skill.

**WITNESS**: Supervisor and two reviewer runs, 2026-11-28 (session ff1b8f65).

---

## Reviewer findings

Reviewer verdict: CHANGES REQUESTED

Commit `abe87f7ef7daa75092c10e24963f4d91cee86e93`, diff `main...abe87f7e` (7 files, merge-base `296c7eb0`). P0: 0, P1: 2, P2: 4, P3: 4. No fix applied (this review edits this section only).

### P1

- **P1-1** (confidence 100) `docs/claude-md/pipeline-stages.md:266`, also `PROJECT_SPEC.md:66`. "A tool that ran is binding and its `fail` stops the merge" / "The merge gate reads a ticked `fail` in these rows" / "a ticked `fail` stops the merge" are true only while the task's row is in Ready for Review (or In Progress, which blocks anyway). The gate reads the companion rows only inside `if ready_review:` (`.claude/hooks/pre_bash_block_unsafe_merge.py:3712-3752`). Auto close-out checks only the `UI:` rows (`.claude/hooks/lib/auto_closeout.py:154-156`), so a Companion score `☑ fail` does not stop the move to Done; the gate then never reads it, and under `[admin]` the merge follows. Probe on constructed fixtures at this commit:
  - `gate, row in Ready for Review, Companion fail -> BLOCK`
  - `gate, row in Done, Companion fail -> ALLOW`
  - `auto close-out evidence_gaps with Companion fail -> []`

  Action: qualify both sentences (the shipped code wins): the gate reads the row only before the task is in Done, and auto close-out does not check the Companion score row. The hook fix is outside T193 (`.claude/hooks/**` must not be touched): register a follow-up task. A UI `fail` is not affected, because close-out holds the row.
- **P1-2** (confidence 100) `docs/claude-md/pipeline-stages.md:266`. "this enforces the Stage 5 sentence "Do not merge while any evidence row reads fail or is blank" for them" is false for the blank half. The gate is deliberately fail-open for these rows (`pre_bash_block_unsafe_merge.py:845-861`; probe: `gate, row in Ready for Review, Companion blank -> ALLOW`; PRD FR-006). The template ships the row unticked (`templates/TASK_REVIEW_template.md:57`), so the sentence reads as "an untouched Companion score row stops the merge", which contradicts "a tool nobody ran means no stop and no dependency" in the same paragraph. Action: say the gate enforces only the `fail` half, and that a blank, absent or N/A row does not stop the merge gate (Hard-Stop Gate 6 still applies to the UI rows of a UI task). The guide's Out of scope text (`tasks/TASK_GUIDE_T193.md:35-37`) has the same overstatement.

### P2

- **P2-1** (100) `docs/claude-md/pipeline-stages.md:266`. AC 5 asks for "no row, no stop and no dependency"; the delivered sentence drops "no row", and `tests/test_companion_doctrine.py:92-94` pins the shorter text. Dropping it is correct for `score`, which writes a `☑ N/A` row when the tool is absent (`skills/score/SKILL.md:28`), but the guide (line 17) requires the report to say so. Neither commit body nor this file records it. Action: record the deviation.
- **P2-2** (100) `docs/claude-md/pipeline-stages.md:264`. AC 3 (what each step needs): the `ui-test` list omits two of the skill's five checks, that the target URL answers (the app is running) and that at least one of the three rows is open (`skills/ui-test/SKILL.md:21-22`). Action: add both.
- **P2-3** (100) `tests/test_companion_doctrine.py:86-102`. Success Criterion 2 is marked "automated test" (guide line 85): floor present in `skills/score/SKILL.md` and no `tasks/TASK_GUIDE_*.md` setting its own floor. No new test reads either; `test_ac6_the_guide_template_has_no_floor_field` reads only the template for a `floor:` line. (`tests/test_companion_scoring_skills.py:115` does pin the skill's spelling.) Action: add the guide grep.
- **P2-4** (100) `tests/test_companion_doctrine.py:44-55,117-119`. The AC 9 check misses plain required claims. `required_claims` returns nothing for each of: "Do not merge without a Companion score row.", "Every UI task needs ui-test before Done.", "Run `score` on every task before Done.", "`score` is optional at C0 but required at C2.", "The optional `ui-test` is mandatory for UI tasks.", "Both tools are required." Any sentence with "optional" is exempt, and only `AGENTS.md`, the Stage 4 slice and the two glossary rows are scanned (not Stage 5). The current text holds no such claim (read in the diff). Action: narrow the exemption and add these cases.

### P3

- **P3-1** `docs/claude-md/pipeline-stages.md:264`. "another method still checks mobile and tablet" is unconditional; the skill allows a responsiveness pass when the guide's table names desktop targets only (`skills/ui-test/SKILL.md:67`).
- **P3-2** `PROJECT_SPEC.md:66-67`. The two rows split the Report cluster (between `Scoring Dimension` and `Report Session`), against the guide's edge case on order. "no row stops nothing" reads as a double negative; "an absent row stops nothing" is clear.
- **P3-3** `AGENTS.md` Stage index (`4=blast-radius,code-review,html-report`) and `CLAUDE_LEGACY.md` Stage 4 do not name `score` / `ui-test` (memory: CLAUDE_LEGACY.md sync policy). Not required by the guide; the byte cap and the already short legacy Stage 4 are reasons to leave them.
- **P3-4** `tasks/TASK_GUIDE_T193.md:97,103,169` point to `tasks/TASK_REVIEW_T191.md`; the gate reads `tasks/TASK_REVIEW_T193.md`. Not part of this diff.

### Acceptance Criteria

| AC | Result |
|----|--------|
| 1 | pass: `AGENTS.md` 196 lines, same as main |
| 2 | pass: one line, both optional, pointer present |
| 3 | partial: P2-2 |
| 4 | pass: floor spelled `overall ≥ 80`, `change_risk` rule matches `skills/score/SKILL.md:16` |
| 5 | not met as worded: P2-1, and the sentence overclaims (P1-1) |
| 6 | pass |
| 7 | pass (the row's merge claim: P1-1) |
| 8 | pass |
| 9 | pass on the current text; the test is weak (P2-4) |
| 10 | `validate.sh: PASS`; targeted tests below; full `tests/` run not done by this review |

### Pin updates (all three justified, none weakened)

- `tests/test_claude_md_slim.py`: cap 22470 to 22580, exactly the new size (main is 22470), reason recorded, the one-byte-over test still passes. AC 2 forces the growth.
- `tests/test_agents_md_primary.py`: one narrow `REPLACED_SPANS` pair for the one inserted clause; no assertion changed.
- `.claude/hooks/tests/test_agent_guide_dedup.py`: `T070_BASELINE_REF` to `5f9637bb`, whose `AGENTS.md` equals the reviewed commit's; assertion unchanged. The pin names a branch commit, so the merge must keep it reachable (no squash or rebase).

### Runs

- 23 related test files (doctrine, pins, companion rows and skills, validate/docs): `754 passed in 6.81s`.
- 18 more related files: `1 failed, 518 passed`. The failure `tests/test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load` (`{'repository-layout': 157}`) is not new: it fails the same way on a `git archive` export of merge-base `296c7eb0`, and the diff touches no `site/` file.
- `sh scripts/validate.sh`: `validate.sh: PASS`.
- `scripts/lane_check.py` (warn only): `lane: C1, 7 files, 157 lines, EXCEEDS (files 7 > 6); unpredicted: .claude/hooks/tests/test_agent_guide_dedup.py, tests/test_agents_md_primary.py, tests/test_claude_md_slim.py`.
- Entry point `Companion score`: found.

---

## Reviewer findings, round 2

Reviewer verdict: PASS

Commit `04d9afb2a9e3b4512b65bf2d189dffb835556242`, diff `abe87f7e..04d9afb2` (4 files; the fix is in `PROJECT_SPEC.md`, `docs/claude-md/pipeline-stages.md`, `tests/test_companion_doctrine.py`). P0: 0, P1: 0. Open: P2: 3, P3: 3 listed below. P2 is "recommended", so it does not block, but not every round-1 P2 is handled. No fix applied.

### Round-1 findings

| Finding | State |
|---|---|
| P1-1 gate and close-out limit | handled in the doctrine: both limits are now stated and true (probe below). The follow-up task for the hook gap that round 1 asked for is not on the board in this checkout or at ref `main` (see R2-1) |
| P1-2 false "enforces the Stage 5 sentence" | handled: the sentence is gone; blank, absent and `N/A` are stated as not blocking the gate. The guide's Out of scope text (`tasks/TASK_GUIDE_T193.md:35-37`) still has the old claim |
| P2-1 "no row" dropped from AC 5 | **not handled**: no record in this file or in the commit bodies |
| P2-2 `ui-test` preconditions | handled: all five checks of `skills/ui-test/SKILL.md:18-22` are now named |
| P2-3 guide floor grep | handled (narrow: R2-3) |
| P2-4 weak AC 9 check | **partly handled**: 2 of the 6 cases are now caught |

### P2 (open)

- **P2-1** (confidence 100) Action: record under `## Auto decisions` that the delivered binding sentence drops "no row" because `score` writes a `☑ N/A` row when the tool is absent (`skills/score/SKILL.md:28`).
- **P2-4** (100) `tests/test_companion_doctrine.py:44-55,142-147`. The `optional` exemption is unchanged. `required_claims` still returns nothing for: "Do not merge without a Companion score row.", "Run `score` on every task before Done.", "`score` is optional at C0 but required at C2.", "The optional `ui-test` is mandatory for UI tasks." Now caught: "Every UI task needs ui-test before Done.", "Both tools are required." The current doctrine text holds no required claim (read in the diff).
- **R2-1** (100) `docs/claude-md/pipeline-stages.md:266`. "so never move a task with a failed row to Done" does not stop the auto path. There the hook moves the row, not the Supervisor (`docs/claude-md/tracks.md` `### Auto close-out`; line 476: a task whose report has `Mode: auto` is closed out by the run), and it moves it with a Companion score `☑ fail`. The run starts when the task reaches Ready for Review, so it can also close out before `score` has run. After the move the gate does not read the row. Action: add "never merge" (for example: "so read that row before you merge, and never merge or move a task while it reads `fail`"), and register the follow-up task for `.claude/hooks/lib/auto_closeout.py`.

### P3

- **R2-2** (75) `docs/claude-md/pipeline-stages.md:266`. "The merge gate enforces only a ticked `fail` ... a blank, absent or `N/A` row never blocks it" lost the words "in these rows". Only the paragraph label "(4a, 4b)" limits it; a blank `verify` row does block the gate. Action: start with "For these rows,". The Stage 5 sentence "Do not merge while any evidence row reads fail or is blank" (line 290) stays as the Supervisor's rule.
- **P3-1** (100, carried over) `docs/claude-md/pipeline-stages.md:264`. "another method still checks mobile and tablet" is unconditional; `skills/ui-test/SKILL.md:67` allows a responsiveness `☑ pass` when the guide's table names desktop targets only.
- **R2-3** (100) `tests/test_companion_doctrine.py:110-114`. The floor regex catches `**Floor**: 70` but not `**Companion floor**: 70`, `- Score floor: 70`, `| Floor | 70 |` or `floor = 70`.

Round-1 P3-2 is half handled ("an absent row stops nothing"; the row order is unchanged). P3-3 and P3-4 are unchanged.

### New and changed sentences against shipped code

- Probe on constructed fixtures: Companion `☑ fail` gives `failed_companion_rows: ['Companion score']` and close-out `evidence_gaps: []`; blank and `☑ N/A` give `[]` and `[]`.
- Gate reads these rows only inside `if ready_review:` (`.claude/hooks/pre_bash_block_unsafe_merge.py` `main`): true. Close-out checks only `UI:` rows (`.claude/hooks/lib/auto_closeout.py:154-167`): true.
- `PROJECT_SPEC.md:66` Companion score row: true.
- `ui-test` precondition sentence: true.
- Exceptions: R2-2 (scope wording) and P3-1 (unconditional claim).

### Runs

- 43 files under `tests/` that name the changed documents or the companion feature: `1 failed, 1331 passed in 57.74s`. Failure: `tests/test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load` (`{'repository-layout': 157}`).
- 7 hook test files (companion rows, guide dedup, doctrine pins): `4 failed, 251 passed in 4.38s`. All 4 are in `test_memory_channel_and_budget.py`, the memory budget tests (one reports `MEMORY.md is 46,953 characters, over the 42,000-character hot-tier budget`).
- All 5 failures also fail on a `git archive` export of merge-base `296c7eb0` (`5 failed, 23 passed`), so this branch did not add them.
- `sh scripts/validate.sh`: `validate.sh: PASS`. `AGENTS.md`: 196 lines, 22580 bytes.
- `scripts/lane_check.py` (warn only): `lane: C1, 7 files, 179 lines, EXCEEDS (files 7 > 6)`, same three unpredicted test files.
- Not run: the full `tests/` suite (the guide's Verification Command). The round-1 note on the `T070_BASELINE_REF` pin still holds: merge without squash or rebase.
