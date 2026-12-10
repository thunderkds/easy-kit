# TASK_GUIDE — T343: a business or direction change is a stop that stays
**Date**: 2026-11-29
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: Supervisor (common-infrastructure)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`)
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the matching process from the Complexity matrix

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row T343 (registered 2026-11-20, user: "yes, start [admin]", after "with admin mode, you have all
right"): "`[admin]` merges every task the session started (no `merge <ID> [admin]` question);
`### Stops that stay` gains "business or direction change" and loses the routine hand-backs."
Row note 2026-11-27: the no-question merge is already on `main` (T317, T348, T354, T372); left to do: the
"business or direction change" stop, and the user's or a Debate's choice of which hand-backs go.

**Restated intent**:
> In auto mode the Supervisor does not decide by itself that the product should do something else than the
> user approved. It stops (in the session loop: parks the ticket) and asks.

**Out of scope**:
- Removing any remaining hand-back (`Approved by` on a new project, settings changes, `git pull`, the second
  `blocked` verify). A 3-Advocate Debate (`## Questions Log`) found none to remove now. The row's clause
  "loses the routine hand-backs" is **not delivered**: it stays an open question for the user, on its own
  board row. T380 stops a hand-back about one ticket from stalling the run.
- Any change to a hook or the merge gate.

**Requirement Refs**: None in `PRD.md` (kit doctrine; the row is the requirement).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed — signed `auto (Supervisor)` (`docs/claude-md/tracks.md` `## Auto mode` row 13)
- [x] Domain terms align with the kit's terms (stop, park, hand-back, PRD, direction)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No Requirement Refs

---

## Dependencies & Reachability

**Depends on**: T341 (Done), T380 (Done)

**Entry point**: `### Stops that stay`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `docs/claude-md/tracks.md` `### Stops that stay` lists a business or direction change, and says what counts and what does not, as the Debate in `## Questions Log` decides | "gains business or direction change" |
| 2 | The text says which tags the stop applies to, and how it pauses (under `[admin]`: the ticket is parked, the run goes on) | "gains ... stop" |
| 3 | `skills/resolve-question/SKILL.md` says a Debate does not decide such a change | the stop must not be decided away |
| 4 | No remaining hand-back is removed, and no hook changes | Out of scope |
| 5 | A test pins 1-4 | Hard-Stop Gate 5 |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | The doctrine text | the stop, its tags and its limits are named | automated test |
| 2 | A branch diff | no hook or gate file under `.claude/hooks/` changes (a pinned stop list in a test there may) | review |

### Verification Command (exact, runnable)

```bash
python3 -m pytest tests/test_t343_direction_stop.py tests/test_tracks.py -q -p no:cacheprovider
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** See `tasks/TASK_REVIEW_T343.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T343.md`.

---

## Approach

**Pattern reference**: the unsettled-Debate stop (T310) in `docs/claude-md/tracks.md` `### Stops that stay`.
**Vital slice**: the one list item and its definition.
**Cut list**: a hook that detects a PRD edit — a text rule only.

---

## Edge Case Checklist

- [ ] A task whose requirement itself asks for a PRD or direction change (that is not a stop)
- [ ] Wording fixes and doc corrections that change no requirement
- [ ] A new project's Stage 0 (rows 1-4 of the auto table)
- [ ] `resolve-question` skill stays under its size limit for Codex (8 KB body) if it was under it
- [ ] Pin-test pre-flight done
- [ ] Stale references: grep for the old list wording and the stop count

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `docs/claude-md/tracks.md` | the new stop in `### Stops that stay`, and the places that list the stops |
| `skills/resolve-question/SKILL.md` | one sentence; two phrases removed to stay under the 8192-byte cap |
| `tests/test_t307_admin_end_to_end.py`, `tests/test_auto_verify.py`, `.claude/hooks/tests/test_stop_attribution_t287.py` | repoint the pinned stop list |
| `tests/test_t343_direction_stop.py` | new |
| Pre-existing pin tests | grep `tests/` and `.claude/hooks/tests/` for `Stops that stay` and the skill's size before editing |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/**` | no gate or hook change |
| `.claude/settings.json` | not this task |

---

## Test Plan

A new text test, red first. Then `tests/test_tracks.py` and every test that greps the changed text.

---

## Questions Log

- 2026-11-29 DEBATE how the "business or direction change" stop is defined and for which tags → every auto tag; one definition with what counts and what does not; no Debate decides it; pause with `Paused: unsure — direction change:` (Advocate 1: all auto modes, `Paused: unsure`; Advocate 2: all auto modes, `Paused: parked`; Advocate 3: all auto modes, `Paused: unsure`) — FACT: `.claude/hooks/stop_auto_mode_check.py` skips a paused task on the `Paused: unsure — ` prefix (reports/question_T343_20261129T073800.html) ⚠ decided for you — please review
- 2026-11-29 DEBATE whether T343 removes any remaining hand-back → remove none; leave the clause to the user on its own row (Advocate 1: keep all, ask the user; Advocate 2: keep all, say the clause is not delivered; Advocate 3: keep all, ask the user on a Todo row) — RULE: all agree (reports/question_T343_20261129T073800.html) ⚠ decided for you — please review

---

## Completion Checklist

- [ ] Implementation done
- [ ] `Skill({ skill: "code-review" })` run
- [ ] `Skill({ skill: "security-review" })` run
- [ ] Tests written AND pass
- [ ] auto verify run
- [ ] memory updated
