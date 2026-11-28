# TASK_REVIEW — T193: Doctrine and glossary say what the companion gate does

> Sibling of `tasks/TASK_GUIDE_T193.md`. Filled by the Supervisor at Stage 4/5.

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

**BEFORE**: captured 2026-11-28T15:23:29Z at `296c7eb0`, before the first implementation commit:

```
$ grep -c 'ui-test\|`score`' AGENTS.md docs/claude-md/pipeline-stages.md
docs/claude-md/pipeline-stages.md:0
AGENTS.md:0
$ grep -ci 'companion score\|evaluate gate' PROJECT_SPEC.md
0
```

**AFTER**:

**DELTA**:

**WITNESS**:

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
