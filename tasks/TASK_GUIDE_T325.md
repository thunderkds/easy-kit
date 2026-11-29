# TASK_GUIDE — T325: a short yes binds only a question that asks to merge or push the task
**Date**: 2026-11-29
**Complexity Level**: C1
**Risk Level**: High
**Priority**: P2
**Assigned agent**: Supervisor (common-infrastructure)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in your role guide
6. C0/C1 task on a single known file: skip `memory/codebase-map.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row T325: "`[admin]` answered-question binding (T323) binds a task named in ANY one-task question, not
only a merge question ("T900 passed verify. Should I wait?" + "yes" binds T900); require a merge/push verb in
the same clause as the task ID." Registered 2026-11-16 from the T323 code review (P2) and security review.

**Restated intent**:
> A short yes lets the merge gate merge or push a task only when the Supervisor's question asked to merge or
> push that task. A yes to any other question about the task binds nothing.

**Out of scope** (what this task explicitly does NOT do):
- The three other bindings (request names the task, guide added after the request, the session loop).
- `SHORT_YES`, `NEGATION`, `CLAUSE_END` and `_named_tasks` behaviour for the typed request.
- A real parser of English. The check is a plain reading of the clause.

**Requirement Refs**: None in `PRD.md` (kit hardening; the row is the requirement).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request — signed `auto (Supervisor)` (`docs/claude-md/tracks.md` `## Auto mode` row 13)
- [x] Domain terms align with the kit's terms (answered-question binding, merge gate, clause)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No Requirement Refs

---

## Dependencies & Reachability

**Depends on**: T323 — `_answered_task` in the merge gate (Done)

**Entry point**: `_answered_task`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | "T900 passed verify. Should I wait?" + `yes [admin]` is refused for the merge and the push of T900, and the refusal carries the answer hint | "binds a task named in ANY one-task question" |
| 2 | A question whose last clause names T900 (ID or branch) and holds the verb `merge` or `push` still binds | "require a merge/push verb in the same clause as the task ID" |
| 3 | A verb in another clause does not count ("T900 passed verify. Shall I merge it?", "T900 is ready to merge. Should I delete the old logs?") | "same clause"; "not only a merge question" |
| 4 | The word inside a branch name, path or longer word (`fix/t900-merge-gate`, `pre-push`, `merged`) does not count as the verb | "a merge/push verb" |
| 5 | The refusal hint and `docs/claude-md/tracks.md` `### Admin tag` item 3 say what a question must hold | the rule the Supervisor must follow |
| 6 | Every T323 locked-oracle case still passes, unedited | no regression |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

**Locked oracle**: `.claude/hooks/tests/test_t323_answered_question.py`

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | The row's example transcript, T900 verified and in Ready for Review | merge and push refused | automated test |
| 2 | "Do you want me to merge `feat/t900-x` into `main`?" + yes | merge allowed | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest .claude/hooks/tests/test_t325_merge_question.py .claude/hooks/tests/test_t323_answered_question.py .claude/hooks/tests/test_admin_tag.py .claude/hooks/tests/test_merge_gate_guard.py -q -p no:cacheprovider
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T325.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T325.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/pre_bash_block_unsafe_merge.py` `_named_tasks` — split at `CLAUSE_END`, read the clause that holds the ID.

**Vital slice**: one verb check inside `_answered_task`.
**Cut list**: tense and synonym handling ("merging", "ship it", "land it") — a refusal only asks the user to type the ID.

Which clause shape counts is decided by a Debate (see `## Questions Log`).

---

## Edge Case Checklist

- [ ] The verb only inside the branch name of the task
- [ ] "merged" / "pushed" (past tense) with a question about something else
- [ ] Two clauses name the task; only one holds the verb
- [ ] The verb after the ID ("T900: shall I wait or merge") and before it
- [ ] A negated ID still drops out
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for the old wording of the hint and of item 3

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | the verb check in `_answered_task`, the hint |
| `.claude/hooks/tests/test_t325_merge_question.py` | new tests, written first |
| `.claude/hooks/tests/merge_gate_guard.py` | add T325 to `AUTHORISED_TASKS` (Supervisor sign-off, `[admin]`) |
| `docs/claude-md/tracks.md` | `### Admin tag` item 3 and `**The merge gate under a session tag.**` |
| Pre-existing pin tests | `test_t323_answered_question.py` (pins `HINT` text: keep it as a substring), `test_merge_gate_guard.py` (guard list). No Change log line: it is written per release (`tests/test_site_changelog.py` header), and parallel sessions would conflict on it |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/tests/test_t323_answered_question.py` | locked oracle |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` `BENIGN_COMMAND_PREFIX`, heredoc and hidden-verb code | T381 in another session |

---

## Test Plan

New pytest file driving the gate's real entry, as T323 does. Full suite once before review.

---

## Questions Log

- 2026-11-29 DEBATE which clause shape binds a short yes → the question's last clause names the task and holds `merge`/`push` as its own word (Advocate 1: the last clause must be a fixed ask form, verb then task; Advocate 2: the last clause names the task and holds the verb; Advocate 3: the last clause names the task and holds the verb) — RULE: AGENTS.md § Karpathy Engineering Principles (Simplicity First) (reports/question_T325_20261129T063800.html) ⚠ decided for you — please review

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T325.md`'s Evidence table
- [ ] `Skill({ skill: "verify" })` run (auto verify)
- [ ] `memory/MEMORY.md` updated (if new patterns or feedback learned)
