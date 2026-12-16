# TASK_GUIDE — T427: delivery-report shows the technical condition, by requirement, from a real run
**Date**: 2026-12-16
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P1 · **Model**: `claude-opus-5-5` (session model: `python3 scripts/ticket_model.py pick`; the owner may override it)
**Assigned agent**: implementer (the Supervisor writes the code itself, test first)
**Agent guide**: `agents/implementer.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/implementer.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/implementer.md`
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md` for directory layout, entry points, and blast-radius hotspots

---

## Requirement (Pillar 1 — Adapt the requirement)

Owner, 2026-12-16: "I want to update 2 skill, for delivery-report, we focus on technical condition, which pass the requirement testing, run by project. create visual-review-changes, good for users to checking out, anyone to run it to adapt the visual, so 2 purpose focus 2 vision". Asked "Should `delivery-report` run the project's tests itself when it builds the page?", the owner answered "let go".

**Restated intent** (Supervisor's interpretation):
> The delivery-report page tells a reviewer whether the task passes its requirements: for each acceptance criterion, the tests that cover it and their result in a run the renderer makes itself with the project's own commands. A gap (no test mapped, no command, a failed run) shows as a gap, never as a pass.

**Out of scope** (what this task explicitly does NOT do):
- Screens, breaking changes, business flow (T428 `visual-review-changes`).
- Per-test results for runners other than pytest (other runners give one result per command line, by exit code).
- Any change to hooks, the verify run or the merge gate.

**Requirement Refs**: none in `PRD.md` (kit maintenance); source `docs/brainstorming/BRAINSTORMING_LOG_visual-review-changes.md` User Selection; board row T427.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor; the owner's "let go" to "run the project's tests itself")
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist (none in `PRD.md`; board row and brainstorm log)

---

## Dependencies & Reachability

**Depends on**: T419 — `scripts/project_readiness.py` (merged into `upgrading`)
**Entry point**: `skills/delivery-report/render.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | The page has a **Requirements** section: one row per acceptance criterion of the guide's `## Acceptance Criteria` table (number and text), the tests mapped to it, and a result: `pass` (every mapped test passed), `fail` (any mapped test failed or errored), `not run` (mapped tests absent from the run), or `no test mapped` | "technical condition, which pass the requirement testing" |
| 2 | A test maps to AC N when its name holds `ac<N>` as a word part (`test_ac2_x`, `test_x_ac2`, `ac2` in a `::` class or parameter id), or when the review file's or guide's `New test(s)` Evidence row names the test with `AC N` / `ACN` in the same parenthesis (`` `test_x` (AC1, AC2; ...) ``) | "which pass the requirement testing" |
| 3 | The renderer runs the guide's `### Verification Command` block itself, one command line at a time from the project root, with `PYTEST_ADDOPTS` adding `--junitxml=<temp file>` so pytest lines give per-test results; the page shows each line, its exit code, its last output line and its duration, and the commit it ran on | "run by project", owner's "let go" |
| 4 | With no Verification Command block (or only comments), the renderer uses the `test` command from `scripts/project_readiness.py --json` when its status is `found`; with neither, the page says `no test command found` and every mapped AC reads `not run` | "run by project" |
| 5 | A failed line, a timeout (default 1800 s, `--timeout <s>`) or a missing program shows as a fail on the page, and the renderer still writes the page and exits 0; `--no-run` skips the run and every AC with mapped tests reads `not run` | a gap is never a pass |
| 6 | A branch name with `/` (e.g. `feat/t412`) no longer crashes: the file name uses `-` in its place (`delivery-report_feat-t412_<ts>.html`); the page still shows `feat/t412` | crash found 2026-12-16 |
| 7 | All existing tests in `.claude/hooks/tests/test_delivery_report_render.py` and `tests/test_plugin_names.py` still pass; text from commands and guides is escaped on the page | no regression |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | Fixture project, guide with 3 ACs, a Verification Command running a pytest file where AC1's test passes, AC2's fails, AC3 has none | Requirements rows: AC1 pass, AC2 fail, AC3 no test mapped | automated test |
| 2 | Same guide with `--no-run` | AC1 and AC2 `not run`, AC3 `no test mapped`; no command ran | automated test |
| 3 | Verification Command `false` | the line shows exit 1, the page is written, exit 0 | automated test |
| 4 | Branch `feat/t412` | file `delivery-report_feat-t412_*.html` exists | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t427_delivery_report_run.py .claude/hooks/tests/test_delivery_report_render.py tests/test_plugin_names.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T427.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T427.md`.

---

## Approach

**Pattern reference**: `skills/delivery-report/render.py` `parse_evidence_table` (table parsing through `guide_sections.resolve_section`); `scripts/project_readiness.py --json` for the fallback command.

**Vital slice**: AC table parse → test-to-AC map → run the Verification Command lines with a junit file each → Requirements section rows; the `/` file-name fix.
**Cut list**: per-test results for non-pytest runners (exit code per line only); parallel runs of command lines; caching of earlier runs.

The renderer is the only place that changes behaviour; the template gains `{{REQUIREMENTS_ROWS}}` and `{{RUN_ROWS}}` slots. Commands run with `bash -c`, from `ROOT`, `stdin` closed, with a timeout. The Verification Command block is project text written by the Supervisor at Stage 2 (not untrusted external content); the page still escapes every value.

---

## Edge Case Checklist

- [ ] A command line with a trailing `\` continues on the next line
- [ ] Lines starting with `#` are comments; `# ci: skip — <reason>` still runs nothing else special (shown as a comment)
- [ ] Two pytest lines write two junit files; both feed the map
- [ ] A junit test name with a class (`TestX::test_ac1`) or a parameter id (`test_x[ac2]`)
- [ ] `ac1` must not match `ac10` (word part match)
- [ ] An AC table with no rows, or no `## Acceptance Criteria` section: the section says so
- [ ] Output with `<`, `&` or ANSI colour codes is escaped and stripped
- [ ] Pin-test pre-flight: done (row below)
- [ ] Stale references: grep `delivery-report` wording in `docs/claude-md/`, `site/`, `AGENTS.md` for "Demonstration only" claims

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `skills/delivery-report/render.py` | AC parse, test map, run, new slots, `/` fix, `--no-run`, `--timeout`. The list is a starting guess: a file outside it may change with an `Outside the list: <file> — <reason>` line in the commit and report; an acceptance criterion may not change |
| `templates/delivery_report_template.html` | Requirements and Run sections |
| `skills/delivery-report/SKILL.md` | purpose line (technical condition, runs the project's commands), new flags |
| `.claude/hooks/tests/test_t427_delivery_report_run.py` | new tests, AC 1–7 |
| `site/docs.html` | regenerated (`scripts/gen_kit_explorer.py`) if the skill description changes |
| Pre-existing pin tests | `.claude/hooks/tests/test_delivery_report_render.py` (`test_no_unfilled_slots_survive_full_render`: new slots must be filled — keep), `tests/test_plugin_names.py:202-215` (`feat-x` file name — keep), `.claude/hooks/tests/test_skill_spec_conformance.py` (SKILL.md shape — keep), `tests/test_site_content.py` (description text — regenerate) |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/*.py` | no hook leave for T427 |
| `skills/ux-evaluate/`, `skills/release-plan/` | T428 scope |

---

## Test Plan

New `.claude/hooks/tests/test_t427_delivery_report_run.py` with a tmp project (a guide, a review file, a tiny pytest file), running `render.py` as a subprocess, red first. Then the existing delivery-report and plugin-name tests.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Medium risk: the renderer runs commands)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T427.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] Auto verify run — `python3 .claude/hooks/stop_auto_verify.py --start T427`
- [ ] Supervisor notified: task ready for Stage 4 review
