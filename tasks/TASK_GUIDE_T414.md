# TASK_GUIDE — T414: Lean doctrine cut (AGENTS.md to about 60 lines; implementer and reviewer roles)
**Date**: 2026-12-12
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P1
**Assigned agent**: Supervisor (implements, AGENTS.md Hard-Stop Gate 1); analysis and reviewer spawns on Fable (`claude-fable-5-2`)
**Agent guide**: `agents/common-infrastructure.md` (until this task replaces it)

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read your role guide under `agents/`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in your role guide
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Owner, 2026-12-12 [admin]: "Upgrade 1, lean doctrine cut: AGENTS.md from 196 lines to about 60 (keep the
track rule, the hard-stop gates no hook enforces, pointers to the stage docs); replace the four role agents
with implementer and reviewer; remove the "never break character" and "zero deviation" wording; leave every
hook as it is. Tests A1 to A8 (spawn floor under 25k tokens, kit-arms replay scores the same)." "Use Fable
(model claude-fable-5-2) for the analysis work in these tickets (investigation, the cut list, review)."
Source plan: Claude Doc "Easy Kit upgrade plan" (https://claude.ai/artifact/VxQuhqoUQ6s8kLrAWhaRs9),
section "Upgrade 1: lean doctrine cut", tests A1 to A8, regression set R1 to R10. "No check may be
removed or weakened."

**Restated intent**:
> Every session and every spawn pays for less always-on prose: `AGENTS.md` keeps only what no hook
> enforces (the track rule, the hard-stop gates that no hook checks, pointers to the stage docs) and the
> sub-agent roster is two roles, implementer and reviewer, whose stack comes from `PROJECT_SPEC.md`. Every
> hook and gate behaves exactly as before, and the kit-arms replay scores the same.

**Out of scope**:
- Any change to what a hook checks (A7). A hook may change only where it names an old role (for example
  `qa-expert` in the locked-oracle hook), and then only so that the same check holds for the new name.
- Upgrades 2 to 7 (T413 is upgrade 2; T415 is the automation ticket; T416 to T418 are Backlog).
- Pack agents under `packs/` (they are opt-in, not the base roster).

**Requirement Refs**: none in `PRD.md`; the plan's A1 to A8 are the requirement.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor, [admin])
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (spawn floor, doctrine, role guide, Gate)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] Requirement Refs: none (kit-maintenance ticket)

---

## Dependencies & Reachability

**Depends on**: T413 — merge order only (upgrade 2 lands first); no T413 file is needed by this task
**Entry point**: `AGENTS.md` (loaded by `CLAUDE.md` `@AGENTS.md`), `agents/implementer.md`, `agents/reviewer.md`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | A1: `AGENTS.md` has about 60 lines or fewer (test: ≤ 70) and still holds the track rule, every Hard-Stop Gate that no hook enforces, and a pointer to each stage doc | "AGENTS.md from 196 lines to about 60 (keep ...)" |
| 2 | A2: the agent roster (`agents/`, `.claude/agents/`, plugin copies) is exactly `implementer` and `reviewer`; the names `common-infrastructure`, `backend-developer`, `frontend-developer`, `qa-expert` are gone from the roster and from live doctrine (docs, skills, templates), except in history (board, task files, memory, changelogs) | "replace the four role agents with implementer and reviewer" |
| 3 | A3: the kit-arms replay at 3 or more runs per cell scores the same as before the cut | "kit-arms replay scores the same" |
| 4 | A4: a spawn that does nothing costs under 25k tokens (was about 47k) | "spawn floor under 25k tokens" |
| 5 | A5: the same extended-track prompt sent 5 times gives the same track line and Gate 1 behaviour each time | plan test A5 |
| 6 | A6: no match for "never break character" or "zero deviation" in the doctrine | "remove the ... wording" |
| 7 | A7: `hooks/hooks.json`, `plugin/hooks/hooks.json` and `.claude/settings.json` hook entries unchanged; every hook's check holds for the new role names (test on each hook that named an old role) | "leave every hook as it is"; "No check may be removed or weakened" |
| 8 | A8: regression set R1 to R10 passes | plan test A8 |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | `AGENTS.md` after the cut | ≤ 70 lines; holds the named sections | automated test |
| 2 | the repo after the cut | roster = implementer, reviewer; old names only in history | automated test |
| 3 | a do-nothing spawn before and after | token count before ≈ 47k, after < 25k | measured run, pasted |
| 4 | kit-arms replay before and after, ≥ 3 runs per cell | same score | measured run, pasted |
| 5 | each hook that named an old role | same allow/deny for the new name | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q tests/test_t414_lean_doctrine.py
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T414.md`.

---

## Approach

**Pattern reference**: `docs/claude-md/tracks.md` — the doc `AGENTS.md` already points to for the track detail; `agents/common-infrastructure.md` — the role-guide shape the two new guides keep.
**Vital slice**: the `AGENTS.md` cut and the two-role roster; the replay and the token count are evidence.
**Cut list**: filled from the Fable cut-list analysis (each `AGENTS.md` rule marked: a hook enforces it / prose only / no effect on behaviour); recorded in `tasks/TASK_REVIEW_T414.md` § Auto decisions.

1. Fable analysis: the cut list for `AGENTS.md`, the blast radius of the four role names, the kit-arms replay method and cost, the spawn-floor measurement method.
2. Test first: `tests/test_t414_lean_doctrine.py` (A1, A2, A6, A7).
3. BEFORE measurements: spawn floor, kit-arms replay.
4. The cut; the two role guides; rename every live reference; move kept detail to the stage docs.
5. AFTER measurements; regression set.

---

## Edge Case Checklist

- [ ] A text moved out of `AGENTS.md` lands in a doc that a pointer names; nothing a hook or test reads is lost
- [ ] Pin tests on `AGENTS.md` text, size or line count (`test_agent_guide_dedup.py`, memory budget tests): repoint with a written reason
- [ ] The locked-oracle hook and the spawn validator keep their checks for the new names
- [ ] Plugin names (`easy-kit:<name>`) and Codex projection still resolve
- [ ] Stale references: grep `README.md`, `site/`, `docs/`, `skills/`, `templates/` for the four old names
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `AGENTS.md` | cut to about 60 lines |
| `agents/implementer.md`, `agents/reviewer.md` | new; the four old role guides removed |
| `docs/claude-md/*.md`, `skills/*/SKILL.md`, `templates/*` | old role names to new; detail moved from `AGENTS.md` |
| `.claude/hooks/*.py` that name an old role | the same check for the new name (owner allowed hook changes for T413-T415) |
| `tests/test_t414_lean_doctrine.py` | new |
| Pre-existing pin tests | found by the Fable analysis; repoint with a written reason |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `hooks/hooks.json`, `plugin/hooks/hooks.json`, the hook entries of `.claude/settings.json` | A7: no hook entry changes |
| `.claude/settings.local.json` | owner-only |

---

## Test Plan

Unit tests in `tests/test_t414_lean_doctrine.py`; spawn-floor and kit-arms measurements before and after; the full suite; regression set R1 to R10.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Reviewer: T414 (Fable) with `code-review` and `security-review` (Risk Medium)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T414.md`
- [ ] Auto verify run
- [ ] Memory updated

## Questions Log

- 2026-12-12: the owner's "Allow for T413-T415" covers changes to `.claude/hooks/` and `.claude/settings.json` in this ticket (T413 guide § Questions Log).
