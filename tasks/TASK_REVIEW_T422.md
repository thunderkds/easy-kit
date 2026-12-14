# TASK_REVIEW — T[NNN]: [Short Title]

> Sibling of `tasks/TASK_GUIDE_T[NNN].md`. Everything here is **filled by the reviewer at Stage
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
2. The branch starts from `upgrading` (`ad29b8cb`) and merges into `upgrading` only — RULE: `tasks/TASK_GUIDE_T422.md` § Questions Log (the owner's T415 split, 2026-12-14)
3. T422 may change `.claude/hooks/` and its tests — RULE: `tasks/TASK_GUIDE_T422.md` § Questions Log (the owner, 2026-12-14: hook leave extended to T422-T425)
4. E3 (the loop binding also reading the task's own worktree board) is not built — DEBATED: do not build (Advocate 1: no worktree read, improve the refusal text; Advocate 2: no worktree read, improve the refusal text; Advocate 3: no worktree read, docstring and message only). All three: the read changes a result only for a main-board row in Todo, missing or Done without a note, and there it turns a refusal into an allow ⚠ decided for you — please review
5. The bound scope (another ticket's row blocks only when the command may carry its commits, for every other ticket and every `[admin]` binding) covers merges only; the `main` push keeps the T348 rule; the loop judges a task-branch push against the local default branch, not HEAD (review round 1, F3) — DEBATED: merges only (Advocate 1: merges and the `main` push, not the task-branch push, fix the HEAD gap; Advocate 2: merges and the `main` push, not the task-branch push, fix the HEAD gap; Advocate 3: merges and the `main` push, not the task-branch push). The Supervisor chose an option narrower than all three proposals, by Decide rule 2 (the smaller change; it moves no T348/T380 pin; item 3 names a merge); the HEAD gap is fixed as the Advocates proposed ⚠ decided for you — please review
Checks: in progress — review rounds 1-3 FAIL (`2977a3fd`, `8792c8e9`, `866f20f7`), each finding fixed with a test that was red on the reviewed gate; round 3: R3-1 (P1, one merge base read), R3-2, R3-3, R3-4 and P3s; tests `python3 -m pytest -q .claude/hooks/tests/test_t422_gate_scope.py` (BEFORE at ad29b8cb 19 failed, 45 passed); review round 4 next
Memory: nothing new — the memory pass runs after the review verdict
Not done: merge (admin: after the auto verify pass; into `upgrading` only); auto verify: not started; `code-review` and `security-review` (Stage 4, reviewer spawn)
Paused: auto-mode check failed — extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report 561c519f4fcf]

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

**BEFORE** (2026-12-14, the gate at `ad29b8cb`, before the first implementation commit `9e2752d5`; test commit `5444de60`, command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t422_gate_scope.py`, rerun on the same old gate after the fixture fix):

```
E       AssertionError: assert '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T901\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' is None
E        +  where '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T901\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' = merge_a(<test_merge_gate_t210.Fixture object at 0x71251216ecf0>, PosixPath('/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac1_another_tickets_in_pr0'), '[admin] merge T900', b_path='/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac1_another_tickets_in_pr0/fx/wt-t901')
E       AssertionError: assert '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T901\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' is None
E        +  where '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T901\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' = merge_a(<test_merge_gate_t210.Fixture object at 0x71251218b890>, PosixPath('/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac1_another_tickets_in_pr1'), 'merge T900 [admin]', b_path='/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac1_another_tickets_in_pr1/fx/wt-t901')
              "| verify | ☑ fail | the run failed |\n")
E       AssertionError: assert '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks in Ready for Review missing Stage 5 verify evide...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' is None
E        +  where '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks in Ready for Review missing Stage 5 verify evide...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' = merge_a(<test_merge_gate_t210.Fixture object at 0x71251218bc50>, PosixPath('/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac1_another_tickets_unver0'), b_path='/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac1_another_tickets_unver0/fx/wt-t901')
E       AssertionError: assert '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' is None
E        +  where '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' = reason('git merge main', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_the_default_branch_me0/fx/wt-t900', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_the_default_branch_me0/transcripts/aaaaaaaa-1111-2222-3333-444444444444.jsonl')
E       AssertionError: assert '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' is None
E        +  where '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' = reason('git merge --no-edit main', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_the_default_branch_me1/fx/wt-t900', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_the_default_branch_me1/transcripts/aaaaaaaa-1111-2222-3333-444444444444.jsonl')
E       AssertionError: assert '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' is None
E        +  where '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' = reason('git merge --no-ff main', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_the_default_branch_me2/fx/wt-t900', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_the_default_branch_me2/transcripts/aaaaaaaa-1111-2222-3333-444444444444.jsonl')
E       AssertionError: assert '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' is None
E        +  where '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900\nComplete Stage 4 review...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' = reason('git merge --ff-only main', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_the_default_branch_me3/fx/wt-t900', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_the_default_branch_me3/transcripts/aaaaaaaa-1111-2222-3333-444444444444.jsonl')
E       AssertionError: assert '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900, T901\nComplete Stage 4 ...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' is None
E        +  where '[hook:pre_bash] Pipeline gate failed — cannot push/merge:\n  • Tasks still In Progress: T900, T901\nComplete Stage 4 ...he tool call and never inherits its subshell (T047). The env var only takes effect when set before the session starts.' = reason(('git merge' + ' main'), '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_another_ticket_in_pro0/fx/wt-t900', '/tmp/pytest-of-hungnguyenhuu/pytest-5/test_ac4_another_ticket_in_pro0/transcripts/aaaaaaaa-1111-2222-3333-444444444444.jsonl')
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac1_another_tickets_in_progress_row_does_not_refuse_the_bound_merge[[admin] merge T900]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac1_another_tickets_in_progress_row_does_not_refuse_the_bound_merge[merge T900 [admin]]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac1_another_tickets_unverified_ready_row_does_not_refuse_the_bound_merge
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[go on with T900-git merge main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[go on with T900-git merge --no-edit main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[go on with T900-git merge --no-ff main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[go on with T900-git merge --ff-only main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[go on with T900 [admin]-git merge main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[go on with T900 [admin]-git merge --no-edit main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[go on with T900 [admin]-git merge --no-ff main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[go on with T900 [admin]-git merge --ff-only main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[run the board [admin]-git merge main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[run the board [admin]-git merge --no-edit main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[run the board [admin]-git merge --no-ff main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_the_default_branch_merges_into_the_own_ticket_branch[run the board [admin]-git merge --ff-only main]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_from_the_main_checkout_with_the_ticket_branch_checked_out
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac4_another_ticket_in_progress_does_not_refuse_the_update
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac6_a_task_branch_with_leftover_markers_is_refused[[admin] merge T900]
FAILED .claude/hooks/tests/test_t422_gate_scope.py::test_ac6_a_task_branch_with_leftover_markers_is_refused[merge T900]
19 failed, 45 passed in 2.93s
```
The red cases: "Tasks still In Progress: T901" (E2), "`[admin]` does not allow this command: main names no single task" (E1), no leftover-marker refusal.

**AFTER** (the same command; final count in the Evidence row): `95 passed` at `2977a3fd` (the 64 above, 30 AC 8 differential cases against `ad29b8cb`, and the loop task-branch push test, red on `caef71e9`: `assert 'Tasks still In Progress: T901' in ''`).

**DELTA**: a session can merge `main` into its own ticket branch, and merge a verified ticket while another ticket is open, with no owner prompt; a branch with leftover conflict markers, and a loop push that carries a held ticket's work, are now refused.

**WITNESS**: [who ran it and when — derived from `memory/event-trace/T422.jsonl`, never the
implementing agent alone]
