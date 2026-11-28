# TASK_REVIEW — T361: A learning record states a general principle and when it applies

> Sibling of `tasks/TASK_GUIDE_T361.md`. Everything here is **filled by the reviewer at Stage
> 4/5** — it is deliberately NOT in the guide, because the implementing agent re-reads the guide on
> every turn and never fills these two sections.
>
> Consumers resolve each section **guide first, this file second** (`.claude/hooks/lib/guide_sections.py`):
> a legacy guide that still carries these sections inline keeps working unchanged, and a stray
> review file can never override an inline section.

---

## Auto decisions

Mode: auto
1. The merge step goes in `self-review` on every run, but only if you change the PRD; not built — DEBATED: park (Advocate 1: a merge step on every run, only if you amend FR-002 and FR-003; Advocate 2: a merge step before the nothing-new stop, after you amend FR-003) ⚠ decided for you — please review
2. The two required sections (AC 1-3) are built and committed on the branch, because neither Advocate nor the PRD disputes them — RULE: `tasks/TASK_GUIDE_T361.md` § Acceptance Criteria
Paused: parked — the merge step conflicts with `docs/prd/PRD_self-review.md` FR-002 ("v1 must not read ... any file `self-review` itself wrote") and FR-003 (no model call with no new review file) — needs: say whether those two rules may change, so that `/self-review` compares learning records on every run, or the merge moves into `learn`
Checks: tests `python3 -m pytest -q tests/test_t361_general_principle.py` — 9 passed, 5 failed (the 5 are the unbuilt merge step); reviews — not run (parked) (auto-checked, not /verify)
Memory: nothing new
Not done: AC 4-6 (the merge step); change log line; code-review, security-review, reviewer, auto verify; HTML page for the Debate; merge (admin: after the auto verify pass)

---
Paused: auto-mode check failed — no `Memory:` line in the report — run the memory pass before you stop and record it there (each entry written, or `Memory: nothing new`); no test run in memory/event-trace/T361.jsonl — write /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T361" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk Medium, but the trace has no `security-review` Skill call [report 89fa885c6424]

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

**BEFORE**: verbatim prior content of `templates/LEARNING-RECORD-FORMAT.md` at `38aa0800` (2026-11-28T04:24Z); `skills/self-review/SKILL.md` has no merge step:

> ### Required Sections
> 
> #### `## Insight`
> 1–3 sentences. State the non-obvious thing that was learned. Avoid restating what is already obvious from the code or docs. Write as a timeless fact, not a narrative.
> 
> #### `## Evidence`
> Explain how this insight was observed or confirmed:
> - User correction (e.g. "user said X was wrong when agent did Y")
> - Pattern seen at least twice in the same project
> - Explicit user statement or preference
> 
> Cite the session date or task ID where relevant.
> 
> #### `## Implications`
> What this insight unlocks or restricts in future sessions. Write concrete directives:
> - "Always do X when Y."
> - "Never do Z unless the user explicitly asks."

**AFTER**: [same command, post-change] OR [verbatim excerpt of the new content]

**DELTA**: [one sentence — what a user can now do that they could not before]

**WITNESS**: [who ran it and when — derived from `memory/event-trace/Txxx.jsonl`, never the
implementing agent alone]
