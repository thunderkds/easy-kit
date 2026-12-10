# TASK_GUIDE — T358: `resolve-question` fan-out scales with risk
**Date**: 2026-11-29
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P2
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Read `PROJECT_SPEC.md`, this file, `skills/resolve-question/SKILL.md` and `tests/test_resolve_question.py`.

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-25, GitHub #98): "`resolve-question` fan-out scales with risk up to 5 read-only agents (now 2–3 Scanners, at most 3 Advocates; T179, T221)". "Cost check with `scripts/token_meter.py` against #95 before merge".

**Restated intent**:
> A High-risk Fact question gets more independent searchers (up to 5) than a Medium one. The Debate's Advocate counts stay as the user ruled them.

**Out of scope**:
- Advocate counts (`T180` D7, a user ruling), the Stop hook, the 3-Debate cap, the Debate triggers and decide rules.
- Reading GitHub issues #98 and #95: `gh` is not logged in here.

**Requirement Refs**: board row T358.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed: `auto (Supervisor)`, from the Debate in `## Questions Log`
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (Scanner, Advocate, Citation)
- [x] Every Acceptance Criterion traces to the Requirement
- [x] No `PRD.md` requirement ID applies

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `Skill({ skill: "resolve-question"`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | Step 3 starts Scanners by Risk: Low 2, Medium 3, High 5; the description says 2-5 | scales with risk, up to 5 |
| 2 | Five starting areas: (a) code and (b) docs always, (c) history at Medium and High, (d) tests and (e) memory records at High | identical prompts err together |
| 3 | An answer is accepted only when 2 or more Scanners agree and no Scanner cites a contrary answer | more searchers must not make acceptance easier |
| 4 | The message to the user has one line per Scanner that ran | follows from AC 1 |
| 5 | Advocate counts and the Stop hook are unchanged | user ruling D7 |
| 6 | The Scanner template moves to `references/scanner.md`; `SKILL.md` stays within 8,192 bytes | Codex cap (T179) |
| 7 | `PROJECT_SPEC.md` and `site/docs.html` hold no old count | stale references |
| 8 | The token cost of a Scanner run is measured with `scripts/token_meter.py` and recorded | "Cost check" |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | `risk=High`, a Fact question with no Citation | the skill text tells the Supervisor to start 5 Scanners, areas (a) to (e) | automated test; run |
| 2 | two Scanners agree, a third cites another answer | not accepted: to the Debate (auto) or the user | automated test; run |

### Verification Command (exact, runnable)

```bash
python3 -m pytest tests/test_t358_scanner_fanout.py tests/test_resolve_question.py -q
```

---

## Approach

**Pattern reference**: `skills/resolve-question/references/advocate.md` (T221 moved a template out for the byte cap).
**Vital slice**: the count line, the two new areas and the contrary-answer rule.
**Cut list**: Advocate counts above 3 (needs a new user ruling).

---

## Edge Case Checklist

- [ ] "not found" is not a contrary answer
- [ ] `SKILL.md` byte cap
- [ ] The kit explorer data in `site/docs.html` is regenerated, not hand-edited (`scripts/gen_kit_explorer.py`)
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for the old counts

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `skills/resolve-question/SKILL.md` | counts, areas, judge rule, message shape |
| `skills/resolve-question/references/scanner.md` | new: the Scanner prompt template |
| `PROJECT_SPEC.md` | Scanner glossary row |
| `site/docs.html` | regenerated kit data and one Change log line |
| `tests/test_t358_scanner_fanout.py` | new |
| Pre-existing pin tests | `tests/test_resolve_question.py`: repoint the template reader and the count phrase |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/stop_auto_mode_check.py` | Advocate counts are unchanged |
| `docs/claude-md/tracks.md` | no Debate rule changes |

---

## Test Plan

The Verification Command, plus every test file that names the skill.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run
- [ ] Tests written AND pass
- [ ] `memory/MEMORY.md` updated

## Questions Log

- 2026-11-29 DEBATE which agent counts should scale with risk, to what number → Scanners Low 2, Medium 3, High 5; Advocates unchanged 0/2/3 (Advocate 1: Scanners 2/3/5, areas (d) tests and (e) memory records, accept only with no cited contrary answer; Advocate 2: the same counts and rule, leaving areas (a) and (b) unchanged) ⚠ decided for you — please review (reports/question_T358_20261129T064607.html)

---

## Owner decision (by the brain, 2026-11-30)

The owner is away and told the brain to choose ("you choose the options in case I don't avail
now"). The choice: **accept the measured cost** recorded in `tasks/TASK_REVIEW_T358.md`
`## Token cost` (one Scanner about $0.23 at the meter's default prices; a High-risk question
starts at most 5). The comparison against GitHub #95 is dropped: no `gh` login is needed. Next:
merge `feat/t358-resolve-fanout` (auto verify passed at `2aeecb33`) by the `[admin]` rules, then
move the task to Done. Reversible: a later task can lower the Scanner counts.
