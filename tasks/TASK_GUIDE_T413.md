# TASK_GUIDE — T413: Upkeep on the newest Claude Code (Interrupt trace record, Stop hook check)
**Date**: 2026-12-12
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P1
**Assigned agent**: Supervisor (implements, AGENTS.md Hard-Stop Gate 1); reviewer spawn `Reviewer: T413` on Fable (`claude-fable-5-2`)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in your role guide
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Owner, 2026-12-12 [admin]: "Upgrade 2, upkeep on the newest Claude Code (2.1.341): run the full hook test
suite and one auto verify on it; add an Interrupt hook that writes a trace record so wake can tell why an
agent stopped; check the Stop hooks against the 2.1.339 last_assistant_message change. Tests B1 to B6."
Source plan: Claude Doc "Easy Kit upgrade plan" (https://claude.ai/artifact/VxQuhqoUQ6s8kLrAWhaRs9),
section "Upgrade 2: upkeep on the newest Claude Code" and its tests B1 to B6, regression set R1 to R10.
Owner constraint: "Any change to this repo's own .claude/settings*.json or .claude/hooks/ is the owner's
to make: stop and ask, do not make it." "No check may be removed or weakened."

**Restated intent**:
> The kit is proven on the Claude Code version installed today (2.1.346, newer than the plan's 2.1.341):
> its suites pass and one auto verify run returns a verdict. When a turn is interrupted, the trace of the
> task gets an `Interrupt` record that names who stopped it, and `wake` prints that reason for each In
> Progress task. The Stop hooks are shown not to depend on an earlier turn's reply.

**Out of scope** (what this task explicitly does NOT do):
- Upgrades 1, 3 to 7 of the plan (T414 is upgrade 1; T416 to T418 are Backlog).
- Changelog versions 2.1.313 to 2.1.333 (the plan lists them as an open check).
- Any change to an existing hook's behaviour, a gate, or a check.
- The Windows backslash change (2.1.341): no hook in this kit rewrites a Bash command (`updatedInput`); checked by grep and recorded as Evidence only.

**Requirement Refs**: none in `PRD.md`; the plan's B1 to B6 are the requirement.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor, [admin])
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (trace, wake, Stop hook, auto verify)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] Requirement Refs: none (kit-maintenance ticket)

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `Interrupt` (hook event name in `hooks/hooks.json`), and `skills/wake/scripts/stop_reasons.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | B1: the full pytest suite (`tests/`, `.claude/hooks/tests/`) and the CI shell suites run on the installed Claude Code (2.1.346); every failure is either fixed or shown to fail the same on `main` before this task | "run the full hook test suite" |
| 2 | B2: one auto verify run on this ticket returns a verdict and writes the `verify` row | "one auto verify on it" |
| 3 | B3: an `Interrupt` event writes one hash-chained record into `memory/event-trace/<task>.jsonl` (the task the session works on, else `_untagged`) with `event: "Interrupt"`, `stopped_by` (the payload's `source`: `user`, `session` or `system`), `reason` (`stop`, `permission_denied`, `rewind`, `other`) and `via` when present (hooks reference, https://code.claude.com/docs/en/hooks: Interrupt is observe-only, its output and exit code are ignored) | "Interrupt hook that writes a trace record" |
| 4 | B3 negative: a payload with no or an unknown stop source still writes a record with `stopped_by: "unknown"`; bad stdin writes nothing; the hook always exits 0 and never blocks | same |
| 5 | B4: `wake` prints, for each In Progress task whose trace's latest record (in this checkout or the task's own worktree) is an `Interrupt`, one line `⚠ stopped: <ID> stopped by <who> (<reason>) at <time>` (`stop_reasons.py` prints the part after the prefix); nothing for a task whose latest record is not an Interrupt | "so wake can tell why an agent stopped" |
| 6 | B5: a test feeds each Stop hook (`stop_review_reminder.py`, `stop_auto_mode_check.py`, `stop_auto_verify.py`) a payload with `last_assistant_message` absent, empty and holding an earlier turn's text, and shows the hook's decision does not change | "check the Stop hooks against the 2.1.339 change" |
| 7 | `hooks/hooks.json` registers the new hook in the existing plugin pattern; no existing entry changes (A7-style diff check) | "no check may be removed or weakened" |
| 8 | B6: regression set R1 to R10 passes | "Tests B1 to B6" |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | Interrupt payload naming a user stop, session working on T999 | one `Interrupt` record in `T999.jsonl`, chain intact | automated test |
| 2 | Interrupt payload with no stop source | record with `stopped_by: "unknown"` | automated test |
| 3 | Board with T999 In Progress and an Interrupt as the last trace record | `stop_reasons.py` prints the `⚠ stopped:` line | automated test |
| 4 | Stop hooks with three `last_assistant_message` shapes | same exit code and output for all three | automated test |
| 5 | Old and new `hooks/hooks.json` | every old entry still present, byte for byte | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q tests/test_t413_cc_upkeep.py
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T413.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/session_start_resume_mark.py` — an event hook that never blocks, always exits 0, fails open with one stderr line; `.claude/hooks/post_tool_trace.py` `append_record` — the chained, anchored trace write.
**Vital slice**: the Interrupt record and the `wake` line; the suites and the verify run are evidence, not code.
**Cut list**: no new trace verifier rule (the existing chain check covers a new record shape); no Windows-specific test.

1. Test first: `tests/test_t413_cc_upkeep.py` covers AC 3 to 7 (the hook is run as a subprocess on a temporary project, the way other hook tests do).
2. Hook script `.claude/hooks/interrupt_trace.py`: reads the event, resolves the task with `task_context.resolve_task_id(event)`, appends the record with the same chain and anchor code as `post_tool_trace.py`. **Owner-only path**: the Supervisor stops and asks before writing it (owner constraint).
3. `hooks/hooks.json`: one `Interrupt` entry in the existing `grep -qsF … || python3 "${CLAUDE_PLUGIN_ROOT}/.claude/hooks/…"` pattern. The project's own `.claude/settings.json` registration is owner-only: the Supervisor gives the owner the exact JSON.
4. `skills/wake/scripts/stop_reasons.py` + one step in `skills/wake/SKILL.md`.
5. B5 test over the three Stop hooks.

---

## Edge Case Checklist

- [ ] Interrupt with no session task: record goes to `_untagged.jsonl`
- [ ] Trace file with a crash-truncated last line: chain helper already handles it
- [ ] `wake` with no trace folder or no In Progress row: prints nothing, exit 0
- [ ] Hook outside a kit project: `exit_outside_kit_project()` exits 0
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for "2.1.311", "2.1.312" claims of the verified version; update where they state "verified on"

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `tests/test_t413_cc_upkeep.py` | new: AC 3 to 7 |
| `.claude/hooks/interrupt_trace.py` | new hook (owner-only path: ask first) |
| `hooks/hooks.json` | one new `Interrupt` entry |
| `skills/wake/scripts/stop_reasons.py`, `skills/wake/SKILL.md` | new wake line |
| Pre-existing pin tests | tests that pin the `hooks/hooks.json` entries or the hook file list (found at Stage 3; repoint only with a written reason) |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.local.json` | owner-only |
| every existing file under `.claude/hooks/` | no gate may change in this ticket (the owner allowed the new `interrupt_trace.py` and the `.claude/settings.json` entry: Questions Log) |

---

## Test Plan

Unit tests in `tests/test_t413_cc_upkeep.py`; the full suite before and after (B1); one auto verify run (B2); regression set R1 to R10 (B6), each by its existing test where one exists.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Reviewer: T413 (Fable) with `code-review` and `security-review` (Risk Medium)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T413.md`
- [ ] Auto verify run
- [ ] `memory/MEMORY.md` updated (if new patterns learned)

## Questions Log

- 2026-12-12 Q (Supervisor to owner): how to handle `.claude/hooks/` and `.claude/settings.json`, which the owner reserved? Options: allow for T413-T415 / allow for T413 only / owner makes them. A (owner, typed in this session): "Allow for T413-T415". Each change still goes through review and auto verify, and no existing check is removed or weakened.
