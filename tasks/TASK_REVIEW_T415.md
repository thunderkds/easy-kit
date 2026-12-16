# TASK_REVIEW — T415: [Short Title]

> Sibling of `tasks/TASK_GUIDE_T415.md`. Everything here is **filled by the reviewer at Stage
> 4/5** — it is deliberately NOT in the guide, because the implementing agent re-reads the guide on
> every turn and never fills these two sections.
>
> Consumers resolve each section **guide first, this file second** (`.claude/hooks/lib/guide_sections.py`):
> a legacy guide that still carries these sections inline keeps working unchanged, and a stray
> review file can never override an inline section.

---

<!-- Optional: the final report, only for a task run in auto mode (the user's `[auto]` or `[admin]` tag; with `[admin]`, the `Not done:` line names `merge (admin: after the auto verify pass)`,
`docs/claude-md/tracks.md` `## Auto mode`). To use it, copy the block below out of this comment, to this
place, and replace every <...>. Keep `Mode: auto` as its first line, exactly as written: T182's hook reads
it. Write it to this file before the run ends; the chat message is a copy, not the report. The same
block is the Supervisor's final chat message. It is not the `delivery-report` page and not
Evidence. A taste decision (what the user wants) also ends with the flag. Write `DEBATED` only when ≥2
Advocate `Agent` calls ran for that question, naming each Advocate's option. A decision with no Advocates is
labelled `RULE`, `FACT` or `SAFER OPTION`, never `DEBATED`. A decision flagged `⚠ decided for you` is a choice, and is never labelled `FACT`. A
safety action a rule requires (for example the backup before a delete) is `RULE` without the flag.
At Risk Medium or High, a `RULE:` counts only when it names a written rule (`path:line`,
`path § <heading>`, or `docs/claude-md/tracks.md` `### <section>`), and a `FACT:` needs a Citation
(`path:line "quoted text"`); without one it is a choice and must be `DEBATED`. Good: `2. backed up the CSV
— RULE: `docs/claude-md/tracks.md` `### Stops that stay``. Bad: `1. kept recurring.csv — RULE: Surgical Changes`.
`Memory:` records the diff-driven memory pass you run before you stop: each entry written, or `nothing new`.
After an auto verify pass the hook, never you, adds `Closed: row moved to Done <date> — …` and moves the row,
or adds `Paused: done not moved — <reason>`. It moves the row only when this block holds `Mode: auto`, a
numbered decision, `Checks:`, `Memory:`, the `Not done:` auto verify slot with its result, and `Not done:`
naming the merge — no `<...>` left (`docs/claude-md/tracks.md` `### Auto close-out`).
With `/verify (yours)`, your pass goes in the `verify` row below: Result `☑ pass`, Notes `/verify by the user, session <id>, commit <sha>`.

## Auto decisions

Mode: auto
1. <what was decided> — RULE: <the rule>
2. <what was decided> — FACT: <path>:<line> "<quoted text>"
3. <what was decided> — DEBATED: <option> (Advocate 1: <its proposal>; Advocate 2: <its proposal>) ⚠ decided for you — please review
4. <what was decided> — SAFER OPTION: <why> ⚠ decided for you — please review
Paused: <only when a stop that stays paused the task: which one, and why>
Checks: tests `<command>` — <result>; reviews <skill — result>; real run `<command>` — printed `<what it printed>` (auto-checked, not /verify)
Memory: <each entry the memory pass wrote, as `file — entry` | nothing new>
Not done: merge (yours); <auto verify: running (T182) | auto verify: <result> | /verify (yours), with [admin] only after the one retry also ended blocked>

-->

## Auto decisions

Mode: auto
1. Track extended, C3, Risk High — RULE: `AGENTS.md` § Tracks ("C2 or above; Risk Medium or High" pick the extended track)
2. The branch starts from `upgrading` (`ad29b8cb`), not `main`, because T415 depends on T414 and edits the gate that T389 changed; the merge target is `upgrading` only — FACT: PROJECT_KANBAN.md:11 "Depends on: T414"
3. T415 splits into sub-tickets T422 (gate scope: items 3, 5, E1-E3), T423 (verify run: items 1, 4), T424 (keep-both resolver: item 6), T425 (Debate filing: E5); T415 stays the parent (AC 7 end to end, AC 8 final, AC 9, AC 10) after T422-T424 are in `upgrading`; the hook leave "T413-T415" extends to T422-T425 — RULE: the owner's answer, 2026-12-14, "Sub-tickets T422-T425 (Recommended)" (AGENTS.md § Permanent Rules: a task above one context splits)
4. Item 6 is built as a resolver script, `scripts/merge_keep_both.py`, run when a merge stops on `PROJECT_KANBAN.md` or `memory/learnings.md`; no `merge=` attribute, no gate change; AC 6 reads "resolved keeping both sides, with no hand edit" — RULE: `tasks/TASK_GUIDE_T415.md` § Questions Log (the owner, 2026-12-14: "Resolver script (Recommended)")
5. Item 5 covers the default branch only (`EASY_KIT_DEFAULT_BRANCH`, default `main`); merging `upgrading` into a ticket branch still needs the owner; no settings change — RULE: `tasks/TASK_GUIDE_T415.md` § Questions Log (the owner, 2026-12-14: "Default branch only (Recommended)")
Checks: in progress — guide written (`9d3d3a77`); Fable analysis committed (`9724aa2e`, `docs/brainstorming/BRAINSTORMING_LOG_T415.md`); no code and no test yet
Memory: nothing new — no code yet; the pass runs after the review verdict
Not done: merge (admin: after the auto verify pass; into `upgrading` only); auto verify: not started; analysis, guide Approach, tests first, implementation, `code-review` and `security-review` (Stage 4), a Debate with 3 Advocates for each choice the Supervisor makes (Risk High); the sub-tickets T422-T425 first
Paused: auto-mode check failed — no test run in memory/event-trace/T415.jsonl — write /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T415" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop; Risk High: `Not done: merge (admin: after the auto v` (`⚠`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 3 Advocates named; Risk High, but no decision was DEBATED with 3 Advocates; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report b8882bd94235]
Paused: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report 62c45e4dcbfd]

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

## AC 8 and AC 9 — one-session run, 2026-12-16 [admin]

**AC 8 (differential, run by hand on `upgrading` 90533bd5):** the five gate test files that T422-T425 changed (`merge_gate_guard.py`, `test_admin_tag.py`, `test_auto_verify_skip_pass.py`, `test_merge_gate_guard.py`, `test_t403_test_only_verify.py`) were taken at `ad29b8cb` and run against the new hooks: `7 failed, 545 passed`. All 7 are owner-approved changes; none newly lets unreviewed, unverified or untested code reach the default branch:
- `test_admin_tag.py::test_sc7_admin_pull_and_octopus_merge_stay_blocked`: `git merge main` in the ticket's own worktree is now allowed (item 5, T422); pull and octopus merge still refused.
- `test_auto_verify_skip_pass.py::test_ac3_...[tests/conftest.py]` and `test_t403_test_only_verify.py::test_ac3_...` (4 cases): a test-only branch now gets a real verdict from running the tests instead of SKIP-as-blocked (item 1, T423); a failing run writes `fail`, which still refuses.
- `test_t403_test_only_verify.py::test_ac5_the_doctrine_names_the_test_only_class`: doctrine text reworded by T423.
Not kept as an automated test: it needs the old files beside the new hooks; re-run by hand with the loop above if the gate changes.

**AC 9:** `.claude/hooks/tests/test_t415_person_still_asked.py`, 6 passed — force push of the own branch refused under `[admin]` (4 spellings, plain push as control); a `.env` write asks with no tag; `release-plan` never deploys.

**AC 9 gaps — owner's decision (not changed):**
1. `git reset --hard`, `git branch -D`, `git clean -f`: no hook in this repo's settings asks. `skills/git-guardrails-claude-code/scripts/block-dangerous-git.sh` is not wired, and as written it blocks every `git push` too.
2. A secret under `[admin]`: the sensitive-path hook logs the write and does not ask (T371; kept by the owner in T399). AC 9 says a person is asked.
3. An incident close: no doctrine names it.
