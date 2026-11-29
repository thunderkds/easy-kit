# TASK_REVIEW — T386: Tests that read live state, or race the hook, fail now and then

> Sibling of `tasks/TASK_GUIDE_T386.md`. Filled at Stage 4/5.

---

## Auto decisions

Mode: auto
1. The truncate-then-write race in the hook's `write_row` is not fixed here; the test poll waits through it, and the hook fix goes to a follow-up ticket — FACT: `tasks/TASK_GUIDE_T386.md:38 "- Any hook code under `.claude/hooks/` other than its `tests/` folder."`
2. One shared module `tests/cwd_guard.py`, loaded by `tests/conftest.py` and `.claude/hooks/tests/conftest.py` — FACT: `tasks/TASK_REVIEW_T385.md:62 "Put the guard where both directories get it (a root `conftest.py`, or the same fixture in the hooks conftest)."`
3. A second, module-scoped autouse guard catches wider scopes — FACT: `tasks/TASK_REVIEW_T385.md:61 "Add a second autouse guard with `scope=\"module\"` and the same body."`
4. A guard that starts in a deleted directory moves to the root first, so the victim runs in place — FACT: `tasks/TASK_GUIDE_T386.md:68 "A guard reads a deleted working directory as \"changed\" and restores it, instead of erroring on the next test"`
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_cwd_guard_t386.py tests/test_cwd_guard_t385.py .claude/hooks/tests/test_bugfix_evidence_parity.py .claude/hooks/tests/test_auto_verify_skip_pass.py tests/test_auto_verify.py` — 493 passed; reviews pending; real run: full suite — pending (auto-checked, not /verify)
Memory: nothing new
Not done: merge (yours); auto verify: not started
Note: the active-task state file was not written (the permission check refused it earlier this session), so `memory/event-trace/T386.jsonl` holds no test run.

---
Paused: auto-mode check failed — no test run in memory/event-trace/T386.jsonl — write /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T386" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop [report 9b7243042623]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | [test file path(s) — required before Done] |
| Verification command run | ☐ pass / ☐ fail | [paste actual output] |
| Negative cases hold | ☐ pass / ☐ fail | [paste the red run against the prior content, or the mutation diff (`git diff --stat`, non-empty) before each verdict] |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☐ N/A | [`overall` and `change_risk` as the tool returned them, the scope, the ref, and the absolute path of the verifier report after a literal `report:` label — e.g. "overall 86 (>= 80), change_risk pass, scope changes, ref `main...HEAD`, report: `/home/me/.easy-verifier-reports/kit/score_changes_20261028T0530Z.html`". The gate reads the path that follows `report:` and nothing else, so with no label, or a path that is absent, the row is unscored — write ☑ N/A instead. ☑ N/A with a reason when neither companion tool was run: the merge gate blocks on ☑ fail only, never on an absent or N/A row] |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☐ N/A | [screenshot path or LLM verdict — required for UI tasks, Hard-Stop Gate 6] |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☐ N/A | [method used + output] |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☐ N/A | [viewports tested, any overflow findings] |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: [pasted timestamped command output showing the thing absent/failing, captured before the
first implementation commit] OR [verbatim excerpt of the prior content, for non-executable changes]

**AFTER**: [same command, post-change] OR [verbatim excerpt of the new content]

**DELTA**: [one sentence — what a user can now do that they could not before]

**WITNESS**: [who ran it and when — derived from `memory/event-trace/Txxx.jsonl`, never the
implementing agent alone]
