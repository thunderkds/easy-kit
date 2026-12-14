# TASK_REVIEW — T423: Verify run — test-only SKIP verdict, moved-out files, one-command retry

> Sibling of `tasks/TASK_GUIDE_T423.md`. Everything here is **filled by the reviewer at Stage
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
1. Track extended, C2, Risk High — RULE: `AGENTS.md` § Tracks ("C2 or above; Risk Medium or High" pick the extended track)
2. The branch starts from `upgrading` (`210c059a`, T422 merged) and merges into `upgrading` only — RULE: `tasks/TASK_GUIDE_T423.md` § Questions Log (the owner, 2026-12-14: "Start T423 now by the normal flow, merging into upgrading only.")
3. T423 may change `.claude/hooks/` and its tests — RULE: `tasks/TASK_GUIDE_T423.md` § Requirement (the owner's hook leave, extended to T422-T425 on 2026-12-14; T423 is in `OWNER_ALLOWED_HOOK_TASKS`, `tests/test_t356_middle_track.py:108`)
4. Options 1-A (the hook runs the tests on a test-only SKIP), 4-A (move created files out, never delete) and 4-E (`--retry <ID>`) — RULE: `tasks/TASK_GUIDE_T423.md` § Approach (from the T415 analysis the owner approved with the split)
5. Files the run created are moved, never deleted — RULE: `docs/claude-md/tracks.md` `### Stops that stay` ("an action that deletes or overwrites data with no backup")
6. One retry per code: `--retry` also refuses when any `<ID>-<sha12>.retry.log` names a commit of the same code, not only the blocked commit — FACT: `tasks/TASK_GUIDE_T423.md:63` "a second `--retry` for the same blocked code starts nothing (exit 1)"
7. The pins of T306 (4 hand steps) and T403 / `test_auto_verify_skip_pass.py` (a test-only SKIP stays `blocked`) are moved, each docstring says why; `test_t189_ac6` gains the read-only `ls-files` — RULE: `tasks/TASK_GUIDE_T423.md` § Requirement ("Pins this ticket moves")
8. The hook's test run uses its own interpreter (`sys.executable`), and an interpreter with no pytest is `blocked` — DEBATED: `sys.executable` plus a pytest check (Advocate 1: keep `sys.executable`, add a test that pins it; Advocate 2: `sys.executable` plus a pytest pre-check that maps a missing pytest to `blocked`, and log the interpreter; Advocate 3: `sys.executable` plus the pytest check, and also map pytest exit codes 2-5 to `blocked`). Exit codes 2-5 stay `fail`: a collection error is a broken test, and Decide rule 2 picks the smaller change. ⚠ decided for you — please review
Checks: tests `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` — 37 passed at `1469ee94`; red run at `210c059a`: 30 failed, 5 passed; full suites: pending
Memory: memory/learnings.md — 2026-12-14 T423: a hook that runs a branch's tests uses its own `sys.executable`; a missing pytest is `blocked`; new git calls in the verify hook stay read-only (`ls-files`)
Not done: merge into `upgrading` (admin: after the auto verify pass); <auto verify: running (T182)>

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
