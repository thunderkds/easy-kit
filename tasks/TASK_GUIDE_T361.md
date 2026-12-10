# TASK_GUIDE — T361: A learning record states a general principle and when it applies
**Date**: 2026-11-28
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P2
**Assigned agent**: common-infrastructure (the Supervisor implements it)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt. Read `memory/MEMORY.md` in full only if your work reaches what the slice misses
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C2 process from the Complexity matrix in your role guide
6. Read `memory/codebase-map.md`

If docs/legacy/ exists (legacy mode): also read `docs/legacy/risk-hotspots.md` and `docs/legacy/architecture.md`.

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, registered 2026-11-25 (GitHub #83):
> "Learning generalises: each Learning Record and `docs/solutions/` entry carries a general principle + \"applies when\"; `self-review` merges 2+ similar specific records into one principle"

User, 2026-11-28: "picking the tasks as parallel and working automate, [admin]".

**Restated intent**:
> A lesson is written so that a later task can use it: the record says what to do in general and when. Records that teach the same thing become one.

**State on `main` at `554526ca`**: `skills/compound/SKILL.md` already requires `## The General Lesson` and `## Applies When` for a `docs/solutions/` entry (T145). A Learning Record has neither section. `self-review` merges nothing.

**Out of scope**:
- Rewriting any record in `memory/learning-records/`
- Any change to the miner, `self_review.py` or its register
- Starting `self-review` from anything but the user's `/self-review`

**Requirement Refs**: None — the repo has no `PRD.md`.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, under `[admin]`: it restates the board row)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (N/A: no `PRD.md`)

---

## Dependencies & Reachability

**Depends on**: None

**Entry point**: `## General principle`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `templates/LEARNING-RECORD-FORMAT.md` requires `## General principle` and `## Applies when`; its filled example and its blank stub hold both | "each Learning Record ... carries a general principle + applies when" |
| 2 | `skills/learn/SKILL.md` Step 5 lists both as required sections and rejects one that is empty or only restates the incident | same |
| 3 | The `docs/solutions/` format in `skills/compound/SKILL.md` keeps both sections (pinned by a test) | "and `docs/solutions/` entry" |
| 4 | `self-review` proposes one merged record when 2 or more active Learning Records teach the same principle; it writes it only on the user's approval | "`self-review` merges 2+ similar specific records into one principle" |
| 5 | An approved merge supersedes the specific records and deletes none | "merges" |
| 6 | Negative: `self-review` is still user-started only, still spawns at most one miner per run, and each edited `SKILL.md` stays at or under 8192 bytes | out of scope; Codex skill cap |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | the format file, `learn`, `compound` | both sections required in each | automated test, red on `main` first |
| 2 | `self-review` text | a merge step: 2+ records, user approval, supersede, no delete | automated test |
| 3 | the existing self-review, learn and resolve tests | green | test run |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q tests/test_t361_general_principle.py tests/test_t278_self_review_docs.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled in `tasks/TASK_REVIEW_T361.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T361.md`.

---

## Approach

**Pattern reference**: `skills/compound/SKILL.md` Phase 2a — the two sections and the "Reject the draft" rule.
**Vital slice**: two required sections and one merge step.
**Cut list**: no back-fill of old records; no merge of `docs/solutions/` files (`compound-refresh` already classifies them Consolidate); no script change.

Where the merge step sits in `self-review` is decided by the Debate in `## Questions Log`.

---

## Edge Case Checklist

- [ ] Fewer than 2 active records: no proposal
- [ ] `user` records and `project` records are never merged into one
- [ ] A run whose `pre` says `nothing-new`
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep `site/`, `docs/`, `agents/`, `skills/` for the LR section list

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `templates/LEARNING-RECORD-FORMAT.md` | two required sections, example, stub |
| `skills/learn/SKILL.md` | Step 5 |
| `skills/self-review/SKILL.md` | merge step |
| `tests/test_t361_general_principle.py` | new |
| `site/docs.html` | change log line |
| Pre-existing pin tests | grep `tests/` and `.claude/hooks/tests/` for `learn/SKILL`, `self-review`, `LEARNING-RECORD`; `tests/test_site_changelog.py` (line equals the board title) |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `memory/learning-records/**` | no back-fill |
| `skills/self-review/scripts/self_review.py` | out of scope |
| `.claude/hooks/**` | unfinished T205 and T379 change the gate |

---

## Test Plan

Text tests first, red on `main`. Then the existing tests that name these files.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T361.md`
- [ ] Auto verify run
- [ ] `memory/MEMORY.md` updated (if new patterns learned)

---

## Questions Log

- 2026-11-28 DEBATE Where does the merge of learning records live? → parked for the user (Advocate 1: `self-review` on every run, only with a PRD change to FR-002 and FR-003; Advocate 2: `self-review` before the nothing-new stop, after a PRD change to FR-003) ⚠ decided for you — please review

---

## Owner decision (by the brain, 2026-11-30)

The owner is away and told the brain to choose ("you choose the options in case I don't avail
now"). The choice: **yes, `docs/prd/PRD_self-review.md` FR-002 and FR-003 may change**, only as
far as the merge step needs, so that `/self-review` merges 2+ similar specific learning records
into one principle, as the ticket title says. Prefer the smaller change (Advocate 2 in
`tasks/TASK_REVIEW_T361.md` on the branch: the merge step before the nothing-new stop, amending
FR-003, and FR-002 only if the step must read records `self-review` wrote). Record each PRD edit
with its reason. Work on the existing branch `fix/t361-general-principle` (worktree `../wt-t361`).
