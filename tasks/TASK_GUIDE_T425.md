# TASK_GUIDE — T425: Debate filing — Advocate and Scanner calls carry their task ID
**Date**: 2026-12-15
**Complexity Level**: C1
**Risk Level**: Low
**Priority**: P2
**Assigned agent**: common-infrastructure (the Supervisor implements; Gate 1)
**Agent guide**: `agents/common-infrastructure.md`
**Track**: extended — T415 slice 4 (slice E of `docs/brainstorming/BRAINSTORMING_LOG_T415.md`); the owner's T426 plan gives each slice its own reviewer and auto verify; batch T426 (A), run in parallel with T424

> Branch `feat/t425-debate-filing` from `upgrading`; merge into `upgrading` only. Hook leave: the owner's "Allow for
> T413-T415" extends to T422-T425; add `T425` to `OWNER_ALLOWED_HOOK_TASKS` in `tests/test_t356_middle_track.py` in the
> first commit.

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in your role guide
6. Read the plan's "E5" section (`git show feat/t415-full-automation:docs/brainstorming/BRAINSTORMING_LOG_T415.md`)

---

## Requirement (Pillar 1 — Adapt the requirement)

T415 E5: "the auto-mode Stop check wanted Advocate calls in this session's trace within 6 hours; Debates from an earlier session had to be re-run (T389: 6 agent calls)". The plan's recommended way, E5-A, which the T415 guide adopts ("E5 keeps T293 for a new session", `tasks/TASK_GUIDE_T415.md` Approach): "file the Advocate call under its task when it is made … add that line to the Advocate and Scanner templates after their fixed first line … The record then sits in `<ID>.jsonl`, which has no 6 h limit. T293's rule is untouched."

**Restated intent**: the Advocate and Scanner templates gain a `Task ID: {task_id}` line right after their fixed first line, and `skills/resolve-question/SKILL.md` says to fill it. The trace hook then files the spawn in `memory/event-trace/<ID>.jsonl`, so the Stop check finds a Debate of the same session after more than 6 hours. A new session still re-runs its Debates (T293 kept).

**Out of scope**: E5-B (count an earlier session's Debate: changes T293); E5-C (raise `CLAUDE_AUTO_CHECK_WINDOW_S`); any change to the Stop check's code.

**Requirement Refs**: none in `PRD.md` (kit upgrade; source is T415 E5).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, 2026-12-15: matches T415 E5 and E5-A)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (Advocate, Scanner, Debate, Citation)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No `PRD.md` refs

---

## Dependencies & Reachability

**Depends on**: none. Branches from `upgrading` at `210c059a` or later.

**Entry point**: `skills/resolve-question/SKILL.md` step 3 (Scanners) and the Debate step (Advocates); the trace hook `.claude/hooks/post_tool_trace.py`; the Stop check `.claude/hooks/stop_auto_mode_check.py`.

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `references/advocate.md` and `references/scanner.md` hold `Task ID: {task_id}` as the second line of the template block; the first line is unchanged | E5-A "add that line … after their fixed first line" |
| 2 | `SKILL.md` step 3 and the Debate step say to fill `{task_id}` with the asking task's ID, and to drop the line when the task is `none`; the old sentence "never the asking task's ID" is replaced, with what the line now causes (the spawn counts toward the task's step budget) | Restated intent |
| 3 | An Advocate spawn whose prompt is the filled template, with no session task pointer, is filed by the trace hook in `memory/event-trace/<ID>.jsonl`, not `_untagged.jsonl` | E5-A "The record then sits in `<ID>.jsonl`" |
| 4 | The Stop check counts 3 such Advocate records dated 7 hours ago in the same session, after the task's first change in that session: no "fewer Advocate calls" failure | E5 case (a) |
| 5 | The same records filed in `_untagged.jsonl` (no `Task ID:` line), 7 hours ago: not counted (as today); records dated before the task's first change in this session: not counted (T293) | "T293's rule is untouched" |
| 6 | `is_advocate_call` still matches the filled template (first line unchanged) | plan: "the first line is what `is_advocate_call` reads" |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | the filled Advocate template for task T951 in a scratch project | trace record in `memory/event-trace/T951.jsonl` | automated test |
| 2 | 3 such records, 7 h old, same session, after the task's first change | Stop check passes the DEBATED line | automated test |
| 3 | the same without the line, or before the first change | not counted | automated test |

### Verification Command (exact, runnable)

```bash
python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t425_debate_filing.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled in `tasks/TASK_REVIEW_T425.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T425.md`.

---

## Approach

**Pattern reference**: the Reviewer prompt, whose second line `Task ID: <ID>` the trace hook and `subagent_stop_reviewer_done.py` already read (`TASK_LINE = re.compile(r"Task ID: (\S+)")`); `task_context._task_id_from_agent_prompt`.

**Vital slice**: two template lines, the SKILL.md text, one test file. No hook code changes, unless the red test shows the trace hook does not file the call under the line (then stop and report: a hook change is out of this slice's scope).

**Cut list**: E5-B, E5-C; a `Task ID:` line in any other template.

---

## Edge Case Checklist

- [ ] `pre_agent_validate_guide.py` with a `Task ID:` line: the spawn must not be refused for an existing guide; say in SKILL.md what happens when the task has no guide (`task=none`: drop the line)
- [ ] `pre_agent_step_limit.py` now counts Advocate and Scanner calls toward the task: SKILL.md already says a Scanner at its limit answers "not found" and an Advocate proposal "none"; keep that text true
- [ ] A session task pointer for another task: which ID wins for the trace record (the prompt line or the pointer)? The test decides; record it
- [ ] Pin-test pre-flight: grep `tests/`, `.claude/hooks/tests/` for the template lines (`Using the repo, answer alone`, `Read-only search. Answer from the repository`, `never the asking task`) and list each pin moved
- [ ] Stale references: grep `docs/claude-md/`, `skills/`, `site/` for "never the asking task's ID"

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `skills/resolve-question/references/advocate.md` | add the `Task ID: {task_id}` line |
| `skills/resolve-question/references/scanner.md` | add the `Task ID: {task_id}` line |
| `skills/resolve-question/SKILL.md` | fill rule; replace "never the asking task's ID" |
| `.claude/hooks/tests/test_t425_debate_filing.py` | new: AC 1-6 |
| `tests/test_t356_middle_track.py` | add `T425` to `OWNER_ALLOWED_HOOK_TASKS` (first commit) |
| `tasks/TASK_REVIEW_T425.md` | review, Evidence, Demonstration |
| Pre-existing pin tests | as the pin-test grep finds (e.g. `test_skill_reference_pointers.py`, `test_skill_spec_conformance.py`, `test_debate_window.py`) |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/stop_auto_mode_check.py` | E5-A changes no check (T293 kept) |
| `.claude/settings.json`, `.claude/settings.local.json` | owner-only |
| `main` (the branch) | merge target is `upgrading` only |

---

## Test Plan

1. Red: write `.claude/hooks/tests/test_t425_debate_filing.py` first; AC 1, 2 and 4 fail on `upgrading` (no line; record in `_untagged.jsonl`, not counted after 6 h); AC 5 and 6 pass already.
2. Green: change the two templates and SKILL.md; the same command passes.
3. Full suites `tests` and `.claude/hooks/tests`; compare failures with `upgrading`.
4. Real run: fill the Advocate template for a scratch task and pipe a PostToolUse event for it into `post_tool_trace.py` in a scratch project; the record lands in `<ID>.jsonl`.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Lint passes
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T425.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] Auto verify run (`python3 .claude/hooks/stop_auto_verify.py --start T425`) — pass
- [ ] `memory/MEMORY.md` updated (if new patterns or feedback learned)
- [ ] Supervisor notified: task ready for Stage 4 review

---

## Questions Log

- 2026-12-14 T415 plan Q6 (E5) → the T415 guide keeps T293 for a new session: E5-A only (`tasks/TASK_GUIDE_T415.md` Approach)
- 2026-12-15 T426 (A) → owner: T424 and T425 run in parallel, each with its own tests, reviewer and auto verify
