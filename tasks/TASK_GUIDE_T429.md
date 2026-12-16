# TASK_GUIDE — T429: wait-what skill (re-pitch a reply that did not land)
**Date**: 2026-12-16
**Complexity Level**: C1
**Risk Level**: Low
**Priority**: P2 · **Model**: `claude-sonnet-5-5` (session model: `python3 scripts/ticket_model.py pick`; the owner may override it)
**Assigned agent**: implementer
**Agent guide**: `agents/implementer.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/implementer.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/implementer.md`
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Owner, 2026-12-16, after the Supervisor proposed skills from `mattpocock/skills` (https://www.skills.sh/mattpocock/skills): "yes, let go" to registering `wait-what` and `handoff`; then "yes, let go with this batch". Source skill: `skills/productivity/wait-what/SKILL.md` in `github.com/mattpocock/skills`, MIT License, "Copyright (c) 2026 Matt Pocock". Its description: "Stop. That last message did not land: re-pitch it." It uses no tools and no files; it re-pitches the last message with a little context in ASD-STE100 Simplified Technical English, with the project's glossary terms.

**Restated intent** (Supervisor's interpretation):
> When a reply did not land, the user types `/wait-what` and the Supervisor says the same thing again, shorter and plainer, by the kit's Writing Principles (ASD-STE100, `AGENTS.md`), with the project's own terms, and ends with the one thing the user must decide or do.

**Out of scope**:
- Any tool call, file write or new decision inside the skill (it restates; it never adds a new proposal).
- Changes to other skills.

**Requirement Refs**: none in `PRD.md` (kit maintenance); board row T429.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist (board row T429)

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `skills/wait-what/SKILL.md`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `skills/wait-what/SKILL.md` exists with frontmatter `name: wait-what` and a `description` that says the user invokes it when the last reply did not land; the skill is user-invoked only (`disable-model-invocation: true` or the kit's equivalent used by other user-only skills, e.g. `self-review`) | "the user types `/wait-what`" |
| 2 | The body tells the Supervisor to re-pitch the **last** reply only: lead with the answer, a little context, plain words by `AGENTS.md` Writing Principles (ASD-STE100), the project's glossary terms (`PROJECT_SPEC.md` glossary, `memory/glossary.md`), keep every number, "not", "only", "unless", file path and command verbatim, end with the one decision or action, and add nothing new | "re-pitches the last message ... ASD-STE100 ... glossary" |
| 3 | The body forbids tool calls and file writes in this skill | "no tools and no files" |
| 4 | A new `THIRD_PARTY_NOTICES.md` at the repo root holds the MIT notice for `mattpocock/skills` ("Copyright (c) 2026 Matt Pocock", the MIT permission text) and lists the kit skills adapted from it: `wait-what`, `handoff` (T430), `grill-with-docs`, `tdd`, `diagnose`, `to-issues`, `git-guardrails-claude-code`; the skill's SKILL.md names its source and points at the notice | MIT License condition |
| 5 | The skill is wired like every other kit skill: `AGENTS.md` stage index (cross-cutting), the plugin skill list and any pin test that lists skills, `MANIFEST` if it lists files, `site/docs.html` regenerated with `python3 scripts/gen_kit_explorer.py`; the full `tests/` suite and the skill tests in `.claude/hooks/tests/` pass | kit consistency |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | The repo after the change | `skills/wait-what/SKILL.md` frontmatter and body hold the AC 1–3 rules | automated test |
| 2 | The repo after the change | `THIRD_PARTY_NOTICES.md` holds the copyright line and the 7 skill names | automated test |
| 3 | Full `tests/` suite | passes (the known live-board test excepted) | test run |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider tests/test_t429_wait_what.py tests/test_plugin_names.py tests/test_agents_md_primary.py tests/test_site_content.py .claude/hooks/tests/test_skill_spec_conformance.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T429.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T429.md`.

---

## Approach

**Pattern reference**: `skills/compact-advisor/SKILL.md` (a short user-invoked, cross-cutting skill); `skills/self-review/SKILL.md` for the user-only frontmatter.
**Vital slice**: the SKILL.md rules (AC 1–3) and the notice (AC 4).
**Cut list**: no glossary-map handling (the kit has one glossary); no example transcripts.

Adapt, do not copy: write the body in the kit's own skill shape (Role, Karpathy commands, Workflow, Communication Protocol, as `write-better-skill` describes), keeping the source's idea.

---

## Edge Case Checklist

- [ ] The last reply had a question: the re-pitch ends with that same question, in one sentence
- [ ] The last reply quoted an error or command: kept verbatim
- [ ] Nothing new is proposed in the re-pitch
- [ ] Pin-test pre-flight: done (row below)
- [ ] Stale references: skill counts in `site/index.html` ("39 skills"), README or docs — update every count the new skill changes

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `skills/wait-what/SKILL.md` | new skill. The list is a starting guess: a file outside it may change with an `Outside the list: <file> — <reason>` line in the commit and report; an acceptance criterion may not change |
| `THIRD_PARTY_NOTICES.md` | new, MIT notice and the adapted skills |
| `AGENTS.md` | stage index: add `wait-what` to Cross-cutting |
| `site/docs.html`, `site/index.html` | regenerated / skill count |
| `tests/test_t429_wait_what.py` | new tests, AC 1–4 |
| Pre-existing pin tests | `tests/test_plugin_names.py` (skill list), `tests/test_agents_md_primary.py`, `tests/test_site_content.py`, `tests/test_site_story.py` (word cap 300 on `site/index.html`), `.claude/hooks/tests/test_skill_spec_conformance.py` — update by the rule each one states |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/*.py` | no hook leave |
| `skills/handoff/` | T430 |
| `skills/delivery-report/`, `templates/delivery_report_template.html` | T427 |

---

## Test Plan

`tests/test_t429_wait_what.py`, written first (red), reading the files: AC 1–4. Then the pin tests above and the full `tests/` suite.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Tests written AND pass
- [ ] Auto verify run — `python3 .claude/hooks/stop_auto_verify.py --start T429`
- [ ] Supervisor notified: task ready for Stage 4 review
