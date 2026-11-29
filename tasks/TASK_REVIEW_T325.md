# TASK_REVIEW — T325: a short yes binds only a question that asks to merge or push the task

> Sibling of `tasks/TASK_GUIDE_T325.md`. Filled by the reviewer at Stage 4/5.

---

## Auto decisions

Mode: auto
1. kept the three other bindings and `_named_tasks` unchanged — RULE: tasks/TASK_GUIDE_T325.md § Requirement (Pillar 1 — Adapt the requirement)
2. which question lets a short yes bind: its last clause names the task and holds `merge` or `push` as its own word — DEBATED: last clause names the task and holds the verb (Advocate 1: the last clause must be a fixed ask form, verb then task; Advocate 2: the last clause names the task and holds the verb; Advocate 3: same as Advocate 2). Picked by AGENTS.md § Karpathy Engineering Principles (Simplicity First): the fixed ask form was not requested. With this choice a last clause such as "Should I revert the merge of T900?" still binds; Advocates 2 and 3 said to write that as a known limit, and `docs/claude-md/tracks.md` now does ⚠ decided for you — please review
3. no Change log line in `site/docs.html` for this task — RULE: tasks/TASK_GUIDE_T325.md § Files to Change (Predicted)
4. review round 1 (P1 untested same-clause rule; P2 colon, bracket, dash, ellipsis and arrow let another question bind; P3 untested verb edges): fixed all — RULE: tasks/TASK_GUIDE_T325.md § Acceptance Criteria (AC 3, a verb in another clause does not count)
5. review round 3's three P3 (doc wording on rare arrows and dashes, and two more refused or bound wordings): not changed, listed under `## Review findings` — RULE: skills/code-review/SKILL.md § Severity Scale (P3 is optional)
Checks: tests `python3 -m pytest .claude/hooks/tests/test_t325_merge_question.py` — red before the change: 12 failed, 7 passed; at `4e490c93`: 53 passed; reviews code-review — three fresh reviewer rounds, last PASS at `4e490c93`; security-review — no findings (rescoped to this task's diff); real run: the gate's own entry in the tests refuses "T900 passed verify. Should I wait?" + yes (auto-checked, not /verify)
Memory: memory/decisions.md — 2026-11-29 T325 a short yes binds only a merge or push question
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session b37e1bd3-40a5-4eea-8bfd-fa884bc02edb, commit 1f1d07157ac51ff0f9f55914464956407c67d5fa, log .claude/verify-runs/T325-1f1d07157ac5.log)
Closed: row moved to Done 2026-11-29 — auto verify pass (session b37e1bd3-40a5-4eea-8bfd-fa884bc02edb, commit 1f1d07157ac51ff0f9f55914464956407c67d5fa); Gates 5 and 6 checked

## Review findings

- Round 1 (`81d86482`): P0 0, P1 1, P2 1, P3 1. Fixed in `d8abc7d3`.
- Round 2 (`d8abc7d3`): PASS, P2 1 (more arrow, bracket and pipe forms), P3 3. Fixed in `4e490c93`.
- Round 3 (`4e490c93`): PASS, no P0 to P2. Open P3: (a) rare arrows and long dashes (`↔ ⇔ ⟹ ~>`, U+2012, U+2E3A) do not end a clause, so the doc's "a long dash" and "an arrow" are wider than the code; (b) a negation cut off by a new clause mark ("Should I not [yet] merge T900?") binds when an earlier clean mention exists; the doc names only the comma and the curly apostrophe; (c) a negation earlier in the sentence ("Verify did not fail: merge T900?") refuses, and the doc does not list it.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t325_merge_question.py`, at `4e490c93`: `53 passed in 57.06s` |
| Verification command run | ☑ pass | 2026-11-29T00:17:15Z at `4e490c93`: `python3 -m pytest .claude/hooks/tests/test_t325_merge_question.py .claude/hooks/tests/test_t323_answered_question.py .claude/hooks/tests/test_admin_tag.py .claude/hooks/tests/test_merge_gate_guard.py -q -p no:cacheprovider` → `1 failed, 389 passed in 137.15s`. The one failure, `test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate`, also fails on `main` (run there alone: `1 failed`) |
| Negative cases hold | ☑ pass | red before the change at `54425536`: `12 failed, 7 passed`; round 1 cases red at `81d86482`: `10 failed, 32 passed`; round 2 cases red at `d8abc7d3`: `9 failed, 44 passed`; reviewer mutants of the clause and verb checks were all killed |
| verify | ☑ pass | auto-run by hook, session b37e1bd3-40a5-4eea-8bfd-fa884bc02edb, commit 1f1d07157ac51ff0f9f55914464956407c67d5fa, log .claude/verify-runs/T325-1f1d07157ac5.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `git diff main...HEAD`: `_answered_task`, `ANSWER_HINT`, `MERGE_ASK`, `ASK_SPLIT`, the new test file, `merge_gate_guard.py` list, `tracks.md`, the guide and this file. security-review rescoped from all of local `main` against the old remote |
| Full smoke suite still green (no regression) | ☑ pass | No regression, but the suite is not green. Full run during `d7397f7c`..`d8abc7d3`: `103 failed, 8637 passed, 7 skipped` (load average 26). The 12 failing files rerun alone: branch `14 failed, 453 passed`, base `54425536` `13 failed, 453 passed`. The one extra, `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main`, compares the gate with the branch's fork point, so every unmerged gate change fails it |
| **Companion score (easy-verifier)** | ☐ N/A | not run: optional tool; code-review and security-review run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: hook and doctrine only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: hook and doctrine only |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: hook and doctrine only |

---

## Demonstration

**BEFORE**: `python3 -m pytest .claude/hooks/tests/test_t325_merge_question.py -q -p no:cacheprovider` at `54425536`, 2026-11-28T23:35:20Z → `12 failed, 7 passed in 2.68s` (the row example "T900 passed verify. Should I wait?" + `yes [admin]` is allowed).

**AFTER**: the same command at `4e490c93`, 2026-11-29T00:17:15Z → `53 passed in 57.06s` (the row example is refused, "Merge T900 into `main`?" + yes is allowed).

**DELTA**: A yes to a question about something else no longer lets the Supervisor merge or push the task named in it.

**WITNESS**: Supervisor session `5d249cbc`, plus three fresh reviewer sub-agents (`ReviewerDone` records for `81d86482`, `d8abc7d3`, `4e490c93` in `memory/event-trace/T325.jsonl`).
