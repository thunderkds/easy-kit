# TASK_GUIDE — T380: The `[admin]` run never stalls; a blocked ticket is parked and noted
**Date**: 2026-11-27
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C2 process from the Complexity matrix in your role guide
6. Read `memory/codebase-map.md`

If docs/legacy/ exists (legacy mode): also read `docs/legacy/risk-hotspots.md` and `docs/legacy/architecture.md`.

---

## Requirement (Pillar 1 — Adapt the requirement)

User, 2026-11-27:
> "with the tag [admin] I expect the agent will run the jobs continous, if the ticket is blocked, let note in the ticket and send to final report when users asking, is it good?"

The Supervisor answered with three gaps, three fixes and one guard, and asked to register them. User:
> "should be, and remember with admin tag we got no block, the jobs continous and note the break to the ticket"

**Restated intent** (Supervisor's interpretation, in the project's domain language):
> Under the `[admin]` session tag, nothing that blocks one ticket stops the session loop. The Supervisor parks that ticket, notes the break on the ticket, and picks the next ready ticket. The user can read the session report at any time.

"No block" is read as "the run does not stop". It is not read as "the safety hooks and the merge gate stop blocking". The guard the Supervisor proposed (stop the whole run when two tickets block for the same reason) contradicts "no block", so it is dropped.

**Out of scope** (what this task explicitly does NOT do):
- Removing or weakening any `### Stops that stay` item, safety hook or merge gate check
- Any hook that returns `allow`
- Any change to `[ticket]` or `[auto]`
- The guard "two tickets blocked for the same reason stop the run"
- The Stage 0 questions on a new project (they are not a ticket)

**Requirement Refs**: None — the repo has no `PRD.md`. Related tasks: T306, T310, T317, T348, T354, T372.

This task **reverses design decision D3 of T348** ("a paused row stays In Progress and counts toward the 3"), which the user settled on 2026-11-16. D1 (cap 3), D2 (serial merges), D4 (one session report file) and D5 stay, except that D4's file is now written during the loop.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor stated the "no block" reading and the Blocked section to the user, who answered "continue", 2026-11-27)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (terms are those of `docs/claude-md/tracks.md`)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` and are fully covered (N/A: no `PRD.md`)

> An agent must NOT start implementing until this gate is checked.

---

## Dependencies & Reachability

**Depends on**: None

**Entry point**: `LOOP_CAP`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | Under the `[admin]` loop, a ticket that cannot go on without the user is parked: its report gets a `Paused:` line, its board row moves to `## Blocked` with `Blocked <date>: <reason> — needs: <question or action>`, its branch and worktree stay, and one `PushNotification` is sent | "note the break to the ticket" |
| 2 | AC 1 covers every `[admin]` hand-back that concerns one ticket: each `### Stops that stay` item, a `fail` verify, the second `blocked` verify, a merge conflict, a merge gate refusal, a needed `git pull`, a needed settings change, and a review that the fix rounds cannot pass | "with admin tag we got no block" |
| 3 | A parked ticket does not count toward the cap of 3. With 3 or more parked tickets, the gate still binds a new loop ticket's merge | "the jobs continous" |
| 4 | The Stop check does not block the stop for, or rewrite the report of, a parked ticket (row in `## Blocked`, report holds a `Paused:` line). It reports it on stderr. Every other ticket is checked as before | "the jobs continous" |
| 5 | Negative: the merge gate refuses a merge, and the `main` push, of a parked ticket's branch, with a tag and without one | "no block" must not ship unverified work (out of scope: weakening the gate) |
| 6 | Negative: a failing report whose row is not in `## Blocked`, or a Blocked row with no `Paused:` line, is still checked | same |
| 7 | The session report is written after the first ticket ends and updated after each ticket. Blocked tickets come first, each with reason and needed action. The Supervisor shows it when the user asks, and at the end of the loop | "send to final report when users asking" |
| 8 | After the user answers, the Supervisor moves the parked row back, logs the answer in the ticket's report, and the ticket runs again | "note the break to the ticket" |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | 3 rows in `## Blocked` that this session changed, 1 loop ticket with a passed auto verify | the gate allows its merge and `main` push | automated test |
| 2 | merge of a `## Blocked` ticket's branch, with `[admin]` and without a tag | refused | automated test |
| 3 | one Blocked row with a `Paused:` line and a failing report | Stop check exits without a block, report unchanged, one stderr line | automated test |
| 4 | Blocked row with no `Paused:` line; In Progress row with a failing report | both checked | automated test |
| 5 | 4 held tickets in In Progress / Ready for Review | refused, cap of 3 named | existing test stays green |
| 6 | `tracks.md`, `AGENTS.md`, session report template, `site/` | state AC 1, 2, 7, 8; no old "counts toward the 3" text is left | automated text test + grep |

### Verification Command (exact, runnable)

```bash
for f in .claude/hooks/tests/test_*.py tests/test_*.py; do python3 -m pytest -q "$f" || exit 1; done
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T380.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T380.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/stop_auto_mode_check.py` — the T348 skip of an In Progress ticket with `Paused: unsure — …`; repoint it to `## Blocked` and any loop `Paused:` line.

**Vital slice**: park the row in `## Blocked`, and make the Stop check and the merge gate treat that section correctly.
**Cut list**: the same-reason guard (dropped); a new board section name (`## Blocked` exists); a hook that writes the session report (the Supervisor writes it).

`_session_holds` counts only In Progress and Ready for Review rows (`auto_mode.board_rows`), so moving a row to `## Blocked` already frees its slot. AC 5 is the risk: the gate checks only those two sections, so prove the refusal for a Blocked branch before anything else. `board_rows` matches `###` headings, but the board writes `## Blocked`.

---

## Edge Case Checklist

- [ ] An agent parks a ticket to skip a check: the parked branch cannot be merged (AC 5)
- [ ] A ticket that depends on a parked ticket is not ready
- [ ] A parked ticket is not picked again in the same session until the user answers
- [ ] A push of `main` after another ticket's merge does not carry a parked ticket's commits
- [ ] Online board mode: how a parked row reads there
- [ ] The session hits its usage limit: the report written so far is on disk
- [ ] `[ticket]` and `[auto]` behave as before
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep README, `site/`, `docs/claude-md/`, comments, docstrings, `agents/`, templates for "counts toward the 3" and "asks you to run"

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `docs/claude-md/tracks.md` | `### Session tags`, `### Stops that stay`, `### Admin tag`: parking rule, cap, report timing |
| `.claude/hooks/stop_auto_mode_check.py` | skip a parked ticket |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | refuse a Blocked branch if it does not already; refusal text |
| `templates/SESSION_REPORT_template.md` | blocked tickets first, updated during the loop |
| `AGENTS.md` | `## Tracks`: one sentence on the session tag, if it needs one |
| `site/docs.html` | session tag text and Change log line |
| Pre-existing pin tests | Candidates: `tests/test_t306_admin_retry_blocked.py`, `tests/test_t307_admin_end_to_end.py`, `tests/test_auto_verify.py`, `.claude/hooks/tests/test_stop_auto_mode_check.py`, `test_t310_admin_unsure_stop.py`, `test_stop_attribution_t287.py`, `merge_gate_guard.py`, the AGENTS.md byte-identity pin. Fill handling before work starts |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | no permission change in this task; it also holds uncommitted work |
| `.claude/hooks/pre_tool_sensitive_path.py` | safety hook; T378 is open on it |

---

## Test Plan

Test first, one test per Success Criteria row, in a temporary git repo as the T348 tests do. Then run the Verification Command.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run
- [ ] Lint passes
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T380.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run — feature confirmed working in running app
- [ ] `memory/MEMORY.md` updated (if new patterns or feedback learned)
- [ ] Supervisor notified: task ready for Stage 4 review
