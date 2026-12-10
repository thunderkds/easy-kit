# TASK_GUIDE — T313: a paused merge never offers a way around the merge gate
**Date**: 2026-11-27
**Complexity Level**: C1
**Risk Level**: Medium
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor writes it, Gate 1)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Read `PROJECT_SPEC.md`, this file, `agents/common-infrastructure.md`, and `docs/claude-md/tracks.md`
`## Auto mode` up to `### Admin tag`.

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, registered 2026-11-15, user: "yes" (to opening a kit task after the HUN-251 hand-back): auto
verify could not start, and the Supervisor handed the user `! git ... merge` and `! git ... push origin
main` ("hooks don't apply to commands you run with !"), which skips the verify gate and the review file's
own "merge HUN-252 first" note. "Under `[admin]` (and `[auto]`), a paused merge must name the real blocker
and the one user fix [...], and must never suggest a `!` merge/push that bypasses the merge gate; consider a
`wake`/preflight check that an `online` board has a review status."

**Restated intent**:
> When a merge or push cannot happen in auto mode, the Supervisor says what blocks it and the one thing the
> user does to remove the blocker. It never hands the user a command that goes around the merge gate.

**Out of scope**:
- The `wake`/preflight check that an `online` board has a review status ("consider": not built).
- Any hook change.

**Requirement Refs**: none in `PRD.md`; source is the board row.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed — auto (Supervisor), 2026-11-27, under `[admin]`
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No Requirement Refs

---

## Dependencies & Reachability

**Depends on**: None

**Entry point**: Standalone — N/A

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `docs/claude-md/tracks.md` `## Auto mode` holds a section that covers both `[admin]` and `[auto]`: the report and the chat message name the real blocker and the one user fix | "must name the real blocker and the one user fix" |
| 2 | The section forbids offering the user any `!` or terminal command that merges or pushes around the merge gate, and names the false reason ("hooks do not run there") as no reason | "must never suggest a `!` merge/push" |
| 3 | The section says to keep an order the review file names (merge another task first) | "skips ... the review file's own \"merge HUN-252 first\" note" |
| 4 | Negative: `### Stops that stay` and `### Never in auto mode` are unchanged | surgical change |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | the doctrine file | the section holds AC 1-3 | `tests/test_t313_hand_back.py`, red on `main` first |
| 2 | the pinned sections | unchanged | their existing pin tests pass |

### Verification Command (exact, runnable)

```bash
cd tests && python3 -m unittest test_t313_hand_back
```

---

## Approach

**Vital slice**: one short section in `docs/claude-md/tracks.md`, after `### Never in auto mode`.
**Cut list**: the preflight check; hook enforcement (a hook cannot see a command the user types).

---

## Edge Case Checklist

- [ ] Existing tests that pin `tracks.md` sections or count its headings still pass

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `docs/claude-md/tracks.md` | new section |
| `tests/test_t313_hand_back.py` | new |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/` | no hook change |

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review run
- [ ] Tests written AND pass — output in `tasks/TASK_REVIEW_T313.md`
- [ ] Auto verify run started

---

## Questions Log
