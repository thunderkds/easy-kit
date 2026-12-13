# TASK_REVIEW — T413: Upkeep on the newest Claude Code

> Sibling of `tasks/TASK_GUIDE_T413.md`. Everything here is **filled by the reviewer at Stage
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
1. Track extended, C2, Risk Medium — RULE: `AGENTS.md` § Tracks ("Risk Medium or High" and "more than one session" pick the extended track)
2. Tested on the installed Claude Code 2.1.346, not 2.1.341: it is the newest installed and includes 2.1.339 to 2.1.341 — FACT: tasks/TASK_REVIEW_T413.md:104 "2.1.346 (Claude Code)"
3. Changes to `.claude/hooks/` and `.claude/settings.json` made by the Supervisor — RULE: owner's answer 2026-12-12 to the question "How should I handle .claude/hooks/ and .claude/settings.json?": "Allow for T413-T415" (tasks/TASK_REVIEW_T413.md § Auto decisions)
4. The guide was committed on `main` and copied into the branch with `git checkout main -- tasks/TASK_GUIDE_T413.md`, because the gate refused `git merge --ff-only main` in the worktree ("`[admin]` does not allow this command: main names no single task"); the refused command was not retried in another form — RULE: `docs/claude-md/tracks.md` `### Session tags` (a merge gate refusal is not worked around)
5. The Interrupt hook copies the chained append of `post_tool_trace.py` rather than importing it — FACT: .claude/hooks/subagent_stop_reviewer_done.py:78 "copied: that module runs"
6. `wake` reads the task's own worktree trace too, found in the B3 live run (the session in the worktree wrote its trace there) — RULE: `tasks/TASK_GUIDE_T413.md` § Acceptance Criteria AC 5
7. The wake step's detail moved to `skills/wake/references/stop-reasons.md`, and two edge-case rows that repeat the steps' own text were dropped, to stay under the skill's 8192-byte cap — FACT: tests/test_skill_codex_cap_t355.py:32 "SKILL.md over the"
8. B5 needs no code change: no Stop hook reads `last_assistant_message`, and the test that says so passed before any code — FACT: tests/test_t413_cc_upkeep.py:218 "assert \"last_assistant_message\" not in source"
9. B3 ran through `tmux` in the already-trusted task worktree; the scratch copy's folder-trust prompt was left unanswered (a security prompt stays the owner's) — DEBATED: run only in the trusted worktree (Advocate 1: option (b), run in the worktree and leave any trust prompt to the owner; Advocate 2: option (b), the same, with the owner answering any trust prompt for a scratch copy) ⚠ decided for you — please review
10. Reviewer spawn is `general-purpose` on Fable, not `qa-expert`, because the reviewer must run the `code-review` and `security-review` skills and `qa-expert` has no Skill tool — FACT: agents/qa.md:4 "tools: Read, Write, Edit, Grep, Glob, Bash"
11. T356's no-hook-change pin keeps running on every branch, with the two owner-allowed files named, after round 1 found that limiting it to T356's branch weakened it — RULE: owner, "No check may be removed or weakened" (tasks/TASK_GUIDE_T413.md § Requirement)
12. Round 2's F3 at P3 accepted: R1-R10 are now in the Evidence row `Full smoke suite still green`, R9 closes with this ticket's merge and Done — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4 (PASS means no P0-P2 open)
Checks: tests `python3 -m pytest -q tests .claude/hooks/tests` at `92bfcaa5` — 9779 passed, 2 failed that fail on `main` too (1 more came from an edit during the run, passes alone); regression R1-R8 pass (`t413-regression2.txt`); reviews Reviewer: T413 round 1 FAIL, round 2 PASS at `92bfcaa5` (code-review, security-review); real run B3 Esc wrote `Interrupt user stop terminal`, B4 printed `T413 stopped by user (stop) at 2026-12-12T14:20:48.422326+00:00` (auto-checked, not /verify)
Memory: memory/decisions.md — "2026-12-12 — T413: an `Interrupt` hook records who stopped a turn; `wake` shows it"; the `memory/MEMORY.md` index line is added on `main` after the merge (a MEMORY.md change after the reviewed commit voids the review for the gate)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 15afdd42-6647-4c57-b0c3-682c82b1fd24, commit 91fb1bfe382af3fd3d4a06c3d9f78ff963c453ec, log .claude/verify-runs/T413-91fb1bfe382a.log)
Paused: auto-mode check failed — Risk Medium: decision 2 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 5 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 7 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 8 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 9 (`SAFER OPTION`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 10 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk Medium, but the trace has no `security-review` Skill call [report a0de8efbaf5b]
Paused: auto-mode check failed — Risk Medium: decision 2 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 5 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 7 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 8 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 9 (`SAFER OPTION`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 10 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 2 Advocates named [report 4b56414ef43f]
Closed: row moved to Done 2026-12-12 — auto verify pass (session 448e3cbc-e1ae-4f40-a830-1108cdde0bba, commit bd19be6456253b7ac3232b6655ae668851812437); Gates 5 and 6 checked
Closed: row moved to Done 2026-12-13 — auto verify pass (session 15afdd42-6647-4c57-b0c3-682c82b1fd24, commit 91fb1bfe382af3fd3d4a06c3d9f78ff963c453ec); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t413_cc_upkeep.py` (31 tests: AC 3-7, B3 record shape and chain, B4 worktree lookup, B5 three `last_assistant_message` shapes); `tests/test_t356_middle_track.py` `test_ac6` with the named allowlist (mutation: an unlisted hook change fails it: `AssertionError: hook or settings files changed: ['.claude/hooks/stop_review_reminder.py']`) |
| Verification command run | ☑ pass | `python3 -m pytest -q -p no:cacheprovider tests/test_t413_cc_upkeep.py` → `31 passed` at `92bfcaa5`; reviewer round 2 ran it with three pin files: `204 passed in 1.97s` |
| Negative cases hold | ☑ pass | Red run before the code: `20 failed, 7 passed in 0.71s` (the 7 were the B5 Stop hook checks and the old-entries check, which hold on `main`); unknown/missing `source` → `stopped_by: "unknown"`, bad stdin writes nothing, outside a kit project writes nothing (tests pass) |
| verify | ☑ pass | auto-run by hook, session 15afdd42-6647-4c57-b0c3-682c82b1fd24, commit 91fb1bfe382af3fd3d4a06c3d9f78ff963c453ec, log .claude/verify-runs/T413-91fb1bfe382a.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewer: T413 (Fable `claude-fable-5-2`, general-purpose): round 1 FAIL at `b809efe5` (3 P2: suite pin, weakened pin in the follow-up, R1-R10 evidence), round 2 PASS at `92bfcaa5` (0 P0-P2); `code-review` + `security-review` (method applied by hand to `main...92bfcaa5`: no finding) |
| Full smoke suite still green (no regression) | ☑ pass | R10 at `92bfcaa5` on Claude Code 2.1.346: `3 failed, 9779 passed, 7 skipped, 850 subtests passed in 629.32s`; 2 fail the same on `main` at `ac4985e2` (`test_agent_guide_dedup` AGENTS.md baseline, `test_find_kanban_section_on_real_current_board`; baseline run `2 failed, 9746 passed`); the 3rd (`test_memory_usage_report.py::test_script_does_not_touch_the_real_repository`) came from the Supervisor editing `memory/decisions.md` during the run: alone `9 passed`, with and without the edit. Regression set: R1 `57 passed`, R2 `46 passed`, R3 `42 passed`, R4 `32 passed, 25 subtests`, R5 `28 passed`, R6 `17 passed` + `verify_trace.py T413` `INTACT` in both checkouts, R7 `253 passed` + B2 live run, R8 `207 passed`, R9 this ticket end to end (guide, reviewer, verify, merge, Done), R10 the suite above |
| **Companion score (easy-verifier)** | ☑ N/A | not run: optional, no companion score asked for this ticket |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: hooks, a wake script and docs only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: hooks, a wake script and docs only |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: hooks, a wake script and docs only |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: captured before the first implementation commit (branch head `ac4985e2`, guide only):

```
2026-12-12T11:06:41Z
$ grep -c Interrupt hooks/hooks.json .claude/settings.json
.claude/settings.json:0
hooks/hooks.json:0
$ ls skills/wake/scripts/
dirty_worktrees.py
memory_sections.py
$ claude --version
2.1.346 (Claude Code)
```

**AFTER**: B3 live, 2026-12-12T14:20:48Z: an interactive session in `../wt-T413` (Claude Code 2.1.346, through `tmux`), Esc during `sleep 30`; the trace's last record: `2026-12-12T14:20:48 Interrupt user stop terminal True` (hash present). B4, from the main checkout at 2026-12-12T14:21:51Z: `python3 ../wt-T413/skills/wake/scripts/stop_reasons.py` → `T413 stopped by user (stop) at 2026-12-12T14:20:48.422326+00:00`. `grep -c Interrupt hooks/hooks.json .claude/settings.json` → 1 and 1.

**DELTA**: `wake` now says who stopped an In Progress task's last turn (a person, another session or the system), so the Supervisor no longer guesses from a dirty worktree.

**WITNESS**: the Supervisor ran B3 and B4 (trace `../wt-T413/memory/event-trace/T413.jsonl`, `INTACT`); Reviewer: T413 round 2 (fresh Fable context) re-ran the tests; the auto verify run is the independent check.
implementing agent alone]

---

## Review

**Reviewer: T413** (fresh context, alone, model `claude-fable-5-2`), 2026-12-12.
Reviewed: `main...b809efe5b80b1cef97cd1113d6b3b1556dec9ba2`. Startup reads: `PROJECT_SPEC.md`, `tasks/TASK_GUIDE_T413.md`, `agents/qa.md`.

**Verdict: FAIL at b809efe5** — one P2 open at that commit (F1). No P0, no P1. The branch moved to `f4bb1d1a` while this review ran; that commit answers F1 but is not the reviewed commit, and it opens F2. The code of the task itself (hook, wake script, wiring) has no finding above P3.

### Scope (blast radius)

Read: `.claude/hooks/interrupt_trace.py`, `skills/wake/scripts/stop_reasons.py`, `skills/wake/SKILL.md`, `skills/wake/references/stop-reasons.md`, `hooks/hooks.json`, `plugin/hooks/hooks.json`, `plugin/.claude/hooks/interrupt_trace.py` (symlink), `.claude/settings.json`, `site/docs.html`, the four test files of the diff. Callers and patterns read: `.claude/hooks/post_tool_trace.py:183-246`, `.claude/hooks/subagent_stop_reviewer_done.py:76-150`, `.claude/hooks/lib/task_context.py` (resolution slots), `.claude/hooks/lib/trace_chain.py:50`, the readers of trace `tool_name` (`pre_bash_block_unsafe_merge.py:395,3116`, `stop_auto_mode_check.py:262,627`), `skills/wake/scripts/dirty_worktrees.py`. Skipped: the rest of the repo.

`lane_check.py`: `lane: C2, 14 files, 804 lines, EXCEEDS (lines 804 > 500); unpredicted: .claude/settings.json, plugin/.claude/hooks/interrupt_trace.py, plugin/hooks/hooks.json, site/docs.html, skills/wake/references/stop-reasons.md, tasks/TASK_GUIDE_T413.md, tests/test_plugin_names.py, tests/test_plugin_package.py, tests/test_subagent_sandbox_profile.py` (warn-only; 323 of the lines are the new test file).

Entry point: `Interrupt` is in `hooks/hooks.json:144` and `.claude/settings.json:136`; `skills/wake/scripts/stop_reasons.py` is called from `skills/wake/SKILL.md:37`. Reachable. A live record exists: `memory/event-trace/T413.jsonl` line 1 in this worktree (`"event": "Interrupt", "stopped_by": "user", "reason": "stop", "via": "terminal"`, written on Claude Code 2.1.346), so the event name is real on the installed version and the settings file loads with it.

### Commands run by the reviewer

```
$ python3 -m pytest -q -p no:cacheprovider tests/test_t413_cc_upkeep.py
.............................                                            [100%]
29 passed in 0.88s

$ python3 -m pytest -q -p no:cacheprovider -x tests .claude/hooks/tests      (HEAD = b809efe5)
E       AssertionError: hook or settings files changed: .claude/hooks/interrupt_trace.py
E         .claude/settings.json
FAILED tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change
```

A second full run without `-x` (by then HEAD = `f4bb1d1a`) was cut by my 570 s timeout at 89 %, with no `F` in the last 25 progress lines read. It is not a complete result; I claim nothing from it.

### Findings (code-review, confidence gate applied)

**P0** — None.

**P1** — None.

**P2**

| # | File:line | Finding and failure scenario | Conf. | Action |
|---|---|---|---|---|
| F1 | `tests/test_t356_middle_track.py:103` (at b809efe5), `site/docs.html` and `site/index.html` "blocking hooks (of 15)" | At b809efe5 the full suite has a failure that this branch causes and `main` does not have: `test_ac6_no_hook_or_settings_change` fails with `hook or settings files changed: .claude/hooks/interrupt_trace.py .claude/settings.json`. AC 1 ("every failure is either fixed or shown to fail the same on `main`") is not met at the reviewed commit. The site count "of 15" is also stale against the 16 hooks pinned in `tests/test_plugin_package.py:44`. | 100 | Already changed in `f4bb1d1a`. That commit needs its own reviewer run (the merge gate counts a reviewer on the merged code); see F2. |
| F2 | `tests/test_t356_middle_track.py:104-110` (at `f4bb1d1a`, outside the reviewed diff, read only) | The fix makes the pin return early unless the branch name holds `t356`. T356 is merged, so the test never checks anything again. Before, on every branch, any change under `.claude/hooks/` or to `.claude/settings*.json` failed the suite; that was the only test that noticed a changed or new hook file (`tests/test_subagent_sandbox_profile.py:157-209` still pins `settings.json` line by line, but not hook files). Scenario: a later branch edits `.claude/hooks/pre_bash_block_unsafe_merge.py`; the suite stays green where it was red. The owner's constraint for this task is "No check may be removed or weakened". | 75 | Keep the check alive and name the exception, as `test_sc5` does: allow exactly `.claude/hooks/interrupt_trace.py` and `.claude/settings.json` for T413, fail on any other path. Or ask the owner to accept the removal in writing. |
| F3 | `tasks/TASK_REVIEW_T413.md` Auto decisions `Checks:` (uncommitted), evidence file `t413-regression.txt` | AC 8 asks for R1 to R10. The evidence shows R1, R3 to R8 only: `== R2 merge without a reviewer run is refused` printed `no tests ran in 0.00s`, and R9 and R10 are absent. The report line says "regression R1-R8 pass". | 100 | Run R2 with a selector that collects tests, run R9 and R10, and paste the output in the Evidence table. Evidence gap, not a code defect; it blocks Done, not this code. |

**P3**

| # | File:line | Finding | Conf. | Action |
|---|---|---|---|---|
| F4 | `tasks/TASK_GUIDE_T413.md:139-142` | "Files Must NOT Touch" still lists `.claude/settings.json`, and the Approach says the Supervisor "stops and asks". The diff changes `.claude/settings.json` and adds a hook file. The owner's answer "Allow for T413-T415" is in a commit message, a test comment and the uncommitted Auto decisions item 3 only; the guide's Questions Log is empty. I cannot confirm the answer from the repo. | 100 | Owner confirms at merge; record the question and the answer in the guide's Questions Log. |
| F5 | `skills/wake/SKILL.md:70`, `skills/wake/scripts/stop_reasons.py:100` | AC 5 gives the line as `⚠ stopped: <ID> by <who> at <time>`. The printed line is `⚠ stopped: T413 stopped by user (stop) at …` ("stopped" twice, plus the reason). Meaning is kept. | 100 | Drop the word from the script's line or amend the AC. |
| F6 | `.claude/hooks/interrupt_trace.py:52-106` | Third copy of the chained append (`post_tool_trace.py:183-246`, `subagent_stop_reviewer_done.py:76-131`). Same reason as the second copy, and a shared helper would touch existing hooks, which this task forbids. Unlike `post_tool_trace.py:241-245` there is no unchained fallback: a chain error writes no record (stated in the docstring; correct for an advisory record). | 100 | Follow-up ticket: move the append into `lib/`. |
| F7 | `skills/wake/SKILL.md:127,134` (removed rows) | Two Edge Case rows were removed to stay under the 8192-byte cap (file is 8138 bytes; `tests/test_skill_codex_cap_t355.py:28-32`). Both behaviours are still stated (`SKILL.md:34` "Not a git repository."; the truncation steps at `SKILL.md:113-118`). 54 bytes of room remain. | 100 | None now. |
| F8 | `tests/test_t413_cc_upkeep.py:228-256` | The AC 6 run test uses a board with no Ready for Review row and `CLAUDE_AUTO_VERIFY=off`, so each Stop hook leaves on its early path; the same-outcome assertion is weak alone. The source check at `:222-225` carries the proof, and I confirmed by grep that no file under `.claude/hooks/lib/` reads `last_assistant_message` (only a docstring in `subagent_stop_reviewer_done.py:23`). | 75 | Optional: extend the grep test to `.claude/hooks/lib/`. |

**Needs validation** — a stale `⚠ stopped:` line is possible when a session is stopped while its state file names task A and then goes on with calls filed under another task (slot 2b or 4 of `task_context.py`); A's last record stays the Interrupt. Advisory output only; not verified.

### No check removed or weakened (asked for by the spawn prompt)

- `hooks/hooks.json`, `plugin/hooks/hooks.json`: only added lines (one `Interrupt` block; the one `-` line is the closing `]` that gained a comma). Both files are identical. `test_hooks_json_keeps_every_entry_of_main` passes.
- `.claude/settings.json`: 11 added lines, none removed; the new command matches the existing `python3 "$CLAUDE_PROJECT_DIR"/.claude/hooks/<x>.py` form.
- `tests/test_plugin_package.py:44`: count 15 to 16, equality assertion kept.
- `tests/test_subagent_sandbox_profile.py:204-209`: three exact lines added to the allowlist; every other settings change still fails.
- Weakened: nothing at b809efe5. At `f4bb1d1a`: F2.

### Acceptance Criteria

| AC | Result at b809efe5 | Evidence |
|---|---|---|
| 1 (B1 full suites) | **not met** | F1. CI shell suites not run by the reviewer. |
| 2 (B2 auto verify) | open | Not started; it runs after review. |
| 3 (Interrupt record) | met | `interrupt_trace.py:118-137`; tests `:64-98`; live record in `memory/event-trace/T413.jsonl`. |
| 4 (negative) | met | tests `:103-141`: unknown source, long reason, bad stdin, non-kit folder; exit 0 always (`:141-143`). |
| 5 (wake line) | met (wording: F5) | `stop_reasons.py`; tests `:158-207`, `:279-323`; run from the main checkout: no output, exit 0 (main trace has later records). |
| 6 (B5 Stop hooks) | met | tests `:218-256`; F8. |
| 7 (hooks.json) | met | tests `:263-288`. |
| 8 (B6 R1-R10) | **not shown** | F3. |

### Security review (Risk Medium)

The `security-review` skill was invoked; its built-in scope was the main checkout's diff against the remote, not this task, so I applied its method and filters to `main...b809efe5` by hand. **No finding at or above its confidence bar.** Checked:
- Event text never reaches the trace or the briefing as free text: `source`, `reason`, `via` pass an allowlist (`interrupt_trace.py:47-49,108-109`); `session_id` is a string of at most 128 characters, JSON-encoded, and `wake` does not print it.
- `stop_reasons.py:85-86` prints only values that match `[\w:.+-]{1,64}`, so a trace file in another worktree cannot put a sentence (an instruction to the Supervisor) into the `wake` briefing. Task IDs come from the board by `T\d+`.
- File names: `safe_name(task_id)` for the trace path; the board ID for reads. No path from the event.
- No shell: `subprocess.run` with an argument list (`stop_reasons.py:56`). The `hooks.json` command holds fixed strings only.
- Gates: an `Interrupt` record cannot count as evidence. The merge gate reads only `tool_name` `Bash` (`pre_bash_block_unsafe_merge.py:395`) and `ReviewerDone` (`:3116`); the hook sets `tool_name` to the constant `Interrupt`. The hook is observe-only and exits 0.

### Fixes applied by the reviewer

None (read-only review).

---

## Review round 2

**Reviewer: T413** (fresh context, alone, model `claude-fable-5-2`), 2026-12-12.
Reviewed: `main...92bfcaa53a485fe74abb2dcc44ed11b3a801c5f0`. Startup reads: `PROJECT_SPEC.md`, `tasks/TASK_GUIDE_T413.md`, `agents/qa.md`.

**Verdict: PASS at 92bfcaa5** — no P0, P1 or P2 open. One condition before Done, not before merge of this code: AC 8 is not shown for R9 and R10 (F3, now P3; the reason for the lower severity is in the table, and the Supervisor may overrule it).

### Round 1 findings against 92bfcaa5

| # | Round 1 | Now | Evidence |
|---|---|---|---|
| F1 (P2) | full suite failed on `test_ac6_no_hook_or_settings_change`; site said "of 15" | **closed** | `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` and `tests/test_site_content.py` pass in my run below; `site/docs.html:295` and `site/index.html:73` say "of 16", equal to `tests/test_plugin_package.py:44`. The full suite is the Supervisor's run; I did not run it. |
| F2 (P2) | the T356 pin returned early on every branch but T356's | **closed** | `tests/test_t356_middle_track.py:103-122`: the early return is gone; the pin runs on every branch and subtracts two named paths (`.claude/hooks/interrupt_trace.py`, `.claude/settings.json`), with the owner's answer cited. Any other path under `.claude/hooks/` or `.claude/settings.local.json` fails again. This is the action round 1 asked for. Residue: F9. |
| F3 (P2) | AC 8: R2 collected no test; R9, R10 absent | **partly closed, P3** | R2: I ran its three files with paths that collect (below): 115 passed. R9, R10: still no evidence in the repo, and the repo does not say what they are (the list is in the external plan document, which a repo-only review cannot read). Lowered to P3 because (a) it is an Evidence row for Done, the same class as AC 2 (auto verify), which round 1 listed as open with no finding; (b) the guide's Test Plan checks each R item "by its existing test", and every existing test is in the full suite the Supervisor runs; (c) no code change can answer it. It still blocks Done: paste R1 to R10 with their commands into the Evidence table. |
| F4 (P3) | guide still forbade `.claude/settings.json`; Questions Log empty | **closed** | `tasks/TASK_GUIDE_T413.md:141-142,162`. A reviewer cannot confirm from the repo that the owner typed the answer; the owner sees it at merge. Left over, cosmetic: Approach steps 2 and 3 (`:109-110`) still say the Supervisor "stops and asks" and "gives the owner the exact JSON". |
| F5 (P3) | AC 5 wording differed from the printed line | **closed** | `tasks/TASK_GUIDE_T413.md:71` now gives `⚠ stopped: <ID> stopped by <who> (<reason>) at <time>`, which is what `skills/wake/scripts/stop_reasons.py:100-101` plus the `SKILL.md:70` prefix produce. |
| F6 (P3) | third copy of the chained append | open, follow-up ticket | unchanged; a shared helper would touch existing hooks. |
| F7 (P3) | two Edge Case rows removed for the byte cap | open, no action | unchanged. |
| F8 (P3) | AC 6 run test leaves on the early path | open, optional | unchanged; `grep -rn last_assistant_message .claude/hooks --include=*.py` outside `tests/` still returns only the docstring at `subagent_stop_reviewer_done.py:23`. |

### Scope (blast radius)

Delta since round 1 (`b809efe5..92bfcaa5`, without this file): `site/docs.html`, `site/index.html` (count 15 to 16), `tasks/TASK_GUIDE_T413.md` (AC 5 wording, Must-NOT-Touch table, Questions Log), `tests/test_t356_middle_track.py`. No change to `.claude/hooks/interrupt_trace.py`, `skills/wake/`, `hooks/hooks.json`, `plugin/`, `.claude/settings.json` since round 1; I read the hook, `stop_reasons.py`, `references/stop-reasons.md`, the `SKILL.md` diff and `tests/test_t413_cc_upkeep.py` again in full. Also read: `tests/test_subagent_sandbox_profile.py:152-210` (the other settings pin). Skipped: the rest of the repo.

`lane_check.py`: `lane: C2, 16 files, 822 lines, EXCEEDS (files 16 > 14; lines 822 > 500); unpredicted: .claude/settings.json, plugin/.claude/hooks/interrupt_trace.py, plugin/hooks/hooks.json, site/docs.html, site/index.html, skills/wake/references/stop-reasons.md, tasks/TASK_GUIDE_T413.md, tests/test_plugin_names.py, tests/test_plugin_package.py, tests/test_subagent_sandbox_profile.py, tests/test_t356_middle_track.py` (warn-only; 323 lines are the new test file, about 310 are this review file and the guide).

Entry point: unchanged and reachable (`hooks/hooks.json:144`, `.claude/settings.json:136`, `skills/wake/SKILL.md:37`). Stale-reference sweep: no "of 15" left in `README.md`, `site/`, `docs/`; `2.1.311` and `2.1.312` appear only as dated records of older checks (`PROJECT_SPEC_SITE.md:77`, old task files), none claims the current verified version. `MANIFEST:46` ships `.claude/hooks` as a folder, so the new hook installs with no list change.

### Commands run by the reviewer (HEAD = 92bfcaa5, worktree clean)

```
$ python3 -m pytest -q -p no:cacheprovider tests/test_t413_cc_upkeep.py tests/test_t356_middle_track.py tests/test_site_content.py tests/test_plugin_package.py
204 passed in 1.97s

$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t341_reviewer_done.py .claude/hooks/tests/test_t341_reviewer_gate.py tests/test_merge_gate_review_filter.py      (R2)
115 passed in 5.46s
```

The full suite was not run (the Supervisor runs it).

### Findings (code-review, confidence gate applied)

**P0** — None. **P1** — None. **P2** — None.

**P3**

| # | File:line | Finding and failure scenario | Conf. | Action |
|---|---|---|---|---|
| F3 | Evidence table of this file; `Checks:` line ("regression R1-R8 pass") | See the table above. AC 8 names R1 to R10; R9 and R10 have no evidence in the repo. | 100 | Before Done: paste R1 to R10 with commands and results. |
| F9 | `tests/test_t356_middle_track.py:105-109,121` | The two allowed paths are allowed on every later branch, not only on T413's. A later branch that changes `.claude/settings.json` or edits `interrupt_trace.py` no longer fails this pin. For `settings.json` the other pins still hold: `tests/test_subagent_sandbox_profile.py:160-210` fails on any added or changed line that is not named, and `tests/test_plugin_package.py:44-45` fails when an entry is removed (count 16, plugin equals settings). For `interrupt_trace.py`, an observe-only hook, a later edit is noticed only by its own tests. The owner's leave covers T413 to T415, so the wider allowance matches it for those tickets. | 75 | After T415: decide whether the two names stay. No change now. |

**Needs validation** — unchanged from round 1 (a stale `⚠ stopped:` line when a session's later calls are filed under another task). Advisory output only.

### No check removed or weakened

- `git diff main...92bfcaa5 -- .claude/hooks`: 0 removed lines; one file added (`interrupt_trace.py`). No existing hook file changed.
- `hooks/hooks.json`, `plugin/hooks/hooks.json`, `.claude/settings.json`: added lines only, as in round 1; `test_hooks_json_keeps_every_entry_of_main` passes.
- `tests/test_plugin_package.py:44`: equality assertion kept, 15 to 16. `tests/test_subagent_sandbox_profile.py:204-209`: three exact lines added to the allowlist. `tests/test_plugin_names.py:444`: one script added to a safe-arguments map.
- `tests/test_t356_middle_track.py`: the pin is live on every branch again; narrowed by two named paths (F9). Round 1's F2 weakening is gone.
- `skills/wake/SKILL.md`: two Edge Case rows removed (F7); both behaviours are still stated in the steps.

### Acceptance Criteria

| AC | Result at 92bfcaa5 | Evidence |
|---|---|---|
| 1 (B1 full suites) | met for the two failures this branch caused; full-suite result is the Supervisor's | the two tests that failed after the hook pass now (my run). The Supervisor's log must show only the failures that `main` also has. CI shell suites not run by the reviewer. |
| 2 (B2 auto verify) | open | runs after review. |
| 3 (Interrupt record) | met | `interrupt_trace.py:118-137`; tests `:64-98`. |
| 4 (negative) | met | tests `:103-141`. |
| 5 (wake line) | met | `stop_reasons.py:91-101`; tests `:158-207`, `:279-323`; wording now equal to the AC. |
| 6 (B5 Stop hooks) | met | tests `:218-256`. |
| 7 (hooks.json) | met | tests `:263-288`. |
| 8 (B6 R1-R10) | **not shown for R9, R10** | F3. R1, R3 to R8 by the Supervisor's record; R2 by my run. |

### Security review (Risk Medium)

The `security-review` skill was invoked; it scoped itself to the main checkout's diff against the remote (other tasks' files), so I applied its method and its false-positive filters to `main...92bfcaa5` by hand. **No finding at or above its confidence bar.** The delta since round 1 holds no executable code outside one test. Checked again on the full diff:
- Event text never reaches the trace or the briefing as free text: `source`, `reason`, `via` pass fixed sets (`interrupt_trace.py:47-49,108-109`); `session_id` is a string of at most 128 characters, JSON-encoded, never printed by `wake`.
- `stop_reasons.py:85-86` prints only values matching `[\w:.+-]{1,64}` (no space, no newline), so a trace file in another worktree cannot put an instruction into the `wake` briefing. Task IDs come from the board by `T\d+`.
- Paths: `safe_name(task_id)` for the write; worktree paths come from `git worktree list`, not from the event. No shell: `subprocess.run` with a list (`stop_reasons.py:56`); the `hooks.json` command is a fixed string.
- Gates: the record's `tool_name` is the constant `Interrupt`; the merge gate counts only `Bash` and `ReviewerDone` records, so an Interrupt record is no evidence for any gate. The hook exits 0 always and Claude Code ignores its output.
- The test allowlist change (F9) grants no runtime permission; it changes only what one test tolerates.

### Fixes applied by the reviewer

None (read-only review).

## Review round 3 (merge of upgrading)

Reviewer: T413, fresh context, on commit d558b9d82a70dc9463675c1f4dd235e4d239b825

**Verdict: FAIL** — one P1. The resolved `test_ac6_no_hook_or_settings_change` is weaker than the rule on parent `738085ed` (`upgrading`) for two paths. Nothing else in the merge is wrong: the two branches work together and the suites agree with both parents.

### Scope (blast radius)

The merge `d558b9d8`, parents `e120e4b9` (T413) and `738085ed` (`upgrading` = main `5cd45e3f` + merged T414). Read: `git show --cc d558b9d8` (hand-resolved hunks: `tests/test_t356_middle_track.py`, `site/docs.html`, `site/index.html`; `tasks/TASK_GUIDE_T413.md` kept as T413's), `git diff 738085ed d558b9d8` (18 files, all T413's), and from `git diff e120e4b9 d558b9d8` (66 files, all T414's) the hook files and the tests that pin facts both branches changed. Read in full: `.claude/hooks/interrupt_trace.py`, `tests/test_subagent_sandbox_profile.py:150-210`, rounds 1 and 2 of this file. Not read again: T414's doctrine text (reviewed in `tasks/TASK_REVIEW_T414.md`).

`lane_check.py tasks/TASK_GUIDE_T413.md e120e4b9...HEAD`: `lane: C2, 63 files, 1683 lines, EXCEEDS (files 63 > 14; lines 1683 > 500); unpredicted: …` (warn-only; the 63 files are T414's, brought in by the merge).

Entry point: reachable after the merge (`hooks/hooks.json` and `plugin/hooks/hooks.json` `"Interrupt"` entry, `.claude/settings.json` `"Interrupt"` entry, `skills/wake/SKILL.md:37` runs `stop_reasons.py`). `skills/wake/SKILL.md` is 8138 bytes (cap 8192).

### Commands run by the reviewer (HEAD = d558b9d8, worktree clean before and after)

```
$ python3 -m pytest -q -p no:cacheprovider tests/test_t413_cc_upkeep.py tests/test_t414_lean_doctrine.py tests/test_t356_middle_track.py
46 passed in 1.04s

$ python3 -m pytest -q -p no:cacheprovider tests/test_plugin_package.py tests/test_plugin_names.py tests/test_subagent_sandbox_profile.py tests/test_site_content.py tests/test_site_story.py tests/test_site_visual_first.py tests/test_skill_codex_cap_t355.py tests/test_agents_md_primary.py .claude/hooks/tests/test_locked_oracle.py .claude/hooks/tests/test_agent_guide_dedup.py
423 passed, 1 skipped in 22.45s

$ python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests
FAILED .claude/hooks/tests/test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board
1 failed, 9743 passed, 8 skipped, 850 subtests passed in 597.26s (0:09:57)
```

The one failure is not from the merge. It reads the live board (`T147 owns a row under 'In Progress' … resolved it to 'None'`), and it fails the same way at each parent, run in a throwaway clone:

```
== e120e4b9   1 failed, 18 passed in 0.28s
== 738085ed   1 failed, 18 passed in 0.24s
== d558b9d8   1 failed, 18 passed in 0.25s
```

Shell suites (CI) not run by the reviewer.

Probes of `test_ac6`, run in a throwaway clone of this worktree at `d558b9d8` (`main` = `3ee67289`, fork point `5cd45e3f`); no file of this worktree was changed. "MERGE rule" is `tests/test_t356_middle_track.py` at `d558b9d8`; "T414 rule" is the same file at `738085ed`, placed on the merged tree.

```
P0 merge as is, clean                                              MERGE rule: passed
P1 merged tree, clean                                              T414 rule:  passed
P2 commit "feat(T500): …" to .claude/hooks/interrupt_trace.py      MERGE rule: passed   T414 rule: FAILED
P2 commit "feat(T500): …" to .claude/settings.json                 MERGE rule: passed   T414 rule: FAILED
P2 commit "feat(T500): …" to .claude/hooks/pre_tool_locked_oracle.py   MERGE rule: FAILED   T414 rule: FAILED
P2 commit "feat(T500): …" to .claude/hooks/stop_review_reminder.py     MERGE rule: FAILED   T414 rule: FAILED
P3 uncommitted change to .claude/hooks/interrupt_trace.py          MERGE rule: passed   T414 rule: passed
P3 uncommitted change to .claude/hooks/pre_tool_locked_oracle.py   MERGE rule: passed   T414 rule: passed
P3 uncommitted change to .claude/hooks/stop_review_reminder.py     MERGE rule: FAILED   T414 rule: FAILED
```

Commit subjects that touched hooks or settings since the fork point (`git log --format=%s 5cd45e3f..HEAD -- .claude/hooks .claude/settings.json .claude/settings.local.json`): 10 commits, each names T413 or T414; `interrupt_trace.py` and `.claude/settings.json` are touched only by `f4e07bbc feat(T413): …` and the merge.

### Findings (code-review, confidence gate applied)

**P0** — None.

**P1**

| # | File:line | Finding and failure scenario | Conf. | Action |
|---|---|---|---|---|
| R3-1 | `tests/test_t356_middle_track.py:103-109`, `:136-140` | The merge weakens a check that parent `738085ed` holds. On `upgrading`, a changed hook or settings file passes only when every commit that touched it names T413, T414 or T415 (`_changed_by_allowed_tasks_only`, written for T414 round 1 F9: "a later branch cannot change these files unseen"). The merge adds `rel not in OWNER_ALLOWED_HOOK_CHANGES`, so `.claude/settings.json` and `.claude/hooks/interrupt_trace.py` skip that rule on every later branch. Scenario (probe P2): after this merge a later ticket commits a change to `.claude/settings.json` (for example it removes or repoints a hook entry) or to `interrupt_trace.py`; `test_ac6` passes, and on `upgrading` today it fails. Other pins still catch part of it for `settings.json` (`tests/test_subagent_sandbox_profile.py:160-210` names the allowed lines against `main`, `tests/test_plugin_package.py:44-45` pins count and equality with the plugin); nothing but its own tests catches a later edit of `interrupt_trace.py`. The named set is also not needed: probe P1 shows T414's rule alone passes on the merged tree, because the only commit on those two files names T413. This is round 2's F9 (P3 then, "after T415: decide whether the two names stay"), now a weakening against a parent, so the owner rule "no check may be removed or weakened" applies. Against parent `e120e4b9` the two named paths are no wider than before. | 100 | Take T414's side of the conflict whole: delete `OWNER_ALLOWED_HOOK_CHANGES` and its comment (`:103-109`) and the `rel not in OWNER_ALLOWED_HOOK_CHANGES` clause (`:139`), and drop the "Both rules hold" comment. Then run the three test files again. Not applied by the reviewer (the spawn prompt says edit no code or test). |

**P2** — None.

**P3**

| # | File:line | Finding | Conf. | Action |
|---|---|---|---|---|
| R3-2 | `tests/test_t356_middle_track.py:103-104`; `memory/decisions.md` T413 entry ("the named list in `tests/test_t356_middle_track.py`") | The comment "Any other change fails" is no longer true after the merge (a file whose commits all name T413-T415 also passes). The T413 decision entry names the list as a pin to move when a hook is added. Both go stale with R3-1's fix. | 100 | Fix the comment with R3-1; the Supervisor corrects the memory entry. |
| R3-3 | `.claude/settings.json:87`, `tests/test_subagent_sandbox_profile.py:178` | The T290 hook description still says "other than qa-expert"; T414 made the judge `reviewer` (`.claude/hooks/pre_tool_locked_oracle.py:52`). The same text is on `738085ed`, so the merge did not cause it. Description text only; the hook reads `JUDGES`, not this line. | 100 | Follow-up under T414 or T415 (the line is pinned by test_sc5). No change in this merge. |

**Needs validation** — None new.

### The Supervisor's three questions

1. **test_ac6 against each parent.** Against `e120e4b9` (T413's rule: only the two named files pass): the merge lets more files pass, namely any hook or settings file whose commits all name T413-T415. That part is T414's rule, already on `upgrading`, and it is what lets T414's five changed hook files and nine hook test files pass. Against `738085ed` (T414's rule): weaker for the two named paths (R3-1). The uncommitted-change gap is **not new in this merge**: under T414's rule alone an uncommitted change to `pre_tool_locked_oracle.py` also passes (probe P3), because `git diff` reads the working tree and `git log` reads only commits. An uncommitted change to a file that no allowed commit touched still fails under both rules. That gap belongs to T414's rule on `upgrading`; it is worth its own follow-up, outside this merge.
2. **T413 with T414's renames.** Works. `interrupt_trace.py`, `stop_reasons.py`, `references/stop-reasons.md` and `tests/test_t413_cc_upkeep.py` name no role agent and do not read `JUDGES` or `AGENTS.md`. `hooks/hooks.json` equals `plugin/hooks/hooks.json`, and the plugin list equals the settings list at 16 (`tests/test_plugin_package.py` passes). `SAFE_ARGS` keeps `stop_reasons.py` beside T414's `AGENT_NAMES = ("implementer", "reviewer")`. The site shows "2 spawnable roles" and "blocking hooks (of 16)" on both pages, and the Interrupt row is in the hook table; the three site test files pass.
3. **Other semantic conflicts.** None found. T414's hook edits are role-name text and the `JUDGES` set; T413 added one new hook file and one settings entry; they share no line. Round 2's sentence "No existing hook file changed" now holds for T413's own commits only: `git diff main...HEAD -- .claude/hooks` on this branch also shows T414's reviewed changes.

### Security review (Risk Medium)

The `security-review` skill was invoked. As in round 2 it scoped itself to the main checkout's diff against the remote (other tasks' files), so I applied its method and false-positive filters to the merge by hand. **No finding at or above its confidence bar.** The hand-resolved hunks hold no runtime code: one test and two count strings on the site. The combination adds no path from event text to a gate: the Interrupt record keeps the constant `tool_name` `Interrupt`, which neither the merge gate nor the locked-oracle hook reads, and T414's `JUDGES` rename does not touch it. R3-1 is a weakened test pin, not a runtime hole; it is reported under code-review because of the owner rule.

### Fixes applied by the reviewer

None (read-only review; the spawn prompt forbids code and test edits).

## Review round 4

Reviewer: T413, fresh context, on commit caddfbdc461b34f9f28627bb7a45a453724ed209

**Verdict: PASS** — R3-1 (P1) is fixed and R3-2 (P3) is resolved. No new finding at P0-P2. One P3 note (R4-1), not from this fix.

### Scope (blast radius)

`git diff a06970f6 caddfbdc` (the fix: 2 files, +4 -15) and `git diff 738085ed caddfbdc -- tests/test_t356_middle_track.py`. Startup reads: `PROJECT_SPEC.md`, `tasks/TASK_GUIDE_T413.md`, `agents/reviewer.md`, the round 3 section of this file. Read in full: `tests/test_t356_middle_track.py:95-131` at `caddfbdc`, at `738085ed` and at `e120e4b9`; the T413 entry of `memory/decisions.md`.

`lane_check.py tasks/TASK_GUIDE_T413.md a06970f6...HEAD`: `lane: C2, 1 files, 17 lines, FITS; unpredicted: tests/test_t356_middle_track.py` (warn-only; the guide's "Pre-existing pin tests" row covers this file).

Entry point: still reachable (`"Interrupt"` once each in `hooks/hooks.json`, `plugin/hooks/hooks.json`, `.claude/settings.json`; `skills/wake/SKILL.md:70` names `stop_reasons.py`; `skills/wake/SKILL.md` is 8138 bytes, cap 8192).

### The Supervisor's three checks

1. **R3-1 fixed.** `OWNER_ALLOWED_HOOK_CHANGES`, its comment and the `rel not in OWNER_ALLOWED_HOOK_CHANGES` clause are gone. Against `738085ed` the test file differs by two comment lines only (`tests/test_t356_middle_track.py:127-128`), so the rule is T414's rule, byte for byte. Against `e120e4b9` (T413's named list): the two named files now pass only when every commit that touched them names T413, T414 or T415, which is narrower; the other hook files that pass are T414's, by the rule already on `upgrading` and reviewed in `tasks/TASK_REVIEW_T414.md` (round 3, question 1). The comment's claim "their only commit names T413" is true: `git log 5cd45e3f..HEAD -- .claude/hooks/interrupt_trace.py` and `-- .claude/settings.json` each show only `f4e07bbc feat(T413): …`. My own probes (below) agree with the Supervisor's re-probe.
2. **R3-2 resolved.** The stale comment "Any other change fails" left with the list. The T413 entry of `memory/decisions.md:9` now names "the commit subjects in `tests/test_t356_middle_track.py` `test_ac6` (each commit to a hook or settings file must name T413, T414 or T415; no named file list, R3-1)". `grep -rn "OWNER_ALLOWED_HOOK_CHANGES"` finds the name only in this review file.
3. **Nothing else changed since `d558b9d8`.** `git diff --name-status d558b9d8 caddfbdc`: `M memory/decisions.md`, `M tasks/TASK_REVIEW_T413.md`, `M tests/test_t356_middle_track.py`. The review file change is `89 0` (round 3 appended, no line removed). `memory/decisions.md` changes one line.

### Commands run by the reviewer (HEAD = caddfbdc, worktree clean before and after)

```
$ git diff --name-status d558b9d8 caddfbdc
M	memory/decisions.md
M	tasks/TASK_REVIEW_T413.md
M	tests/test_t356_middle_track.py
$ git diff --numstat d558b9d8 a06970f6
89	0	tasks/TASK_REVIEW_T413.md

$ python3 -m pytest -q -p no:cacheprovider tests/test_t413_cc_upkeep.py tests/test_t414_lean_doctrine.py tests/test_t356_middle_track.py
46 passed in 1.03s

$ python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests
FAILED .claude/hooks/tests/test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board
1 failed, 9743 passed, 8 skipped, 850 subtests passed in 585.06s (0:09:45)
```

The one failure is the known one (it reads the live board, `T147 owns a row under 'In Progress' … resolved it to 'None'`); round 3 showed it fails the same at both parents. The counts equal round 3's run on `d558b9d8`. `test_t380` hooks-own-pause did not fail in this run. Shell suites (CI) not run by the reviewer.

Probes of `test_ac6`, in a new throwaway clone at `caddfbdc` (`/tmp/claude-1000/s/257802561314/scratchpad/probe4`, `main` = `3ee67289`, fork point `5cd45e3f`); no file of this worktree was changed. Each line is `pytest tests/test_t356_middle_track.py -k test_ac6` after one probe commit on a detached `caddfbdc`:

```
P0 clean tree at caddfbdc: 1 passed
P2 commit "feat(T500): probe change" to .claude/hooks/interrupt_trace.py: 1 failed
P2 commit "feat(T500): probe change" to .claude/settings.json: 1 failed
P2 commit "feat(T500): probe change" to .claude/hooks/pre_tool_locked_oracle.py: 1 failed
P2 commit "feat(T500): probe change" to .claude/hooks/stop_review_reminder.py: 1 failed
P2 commit "feat(T415): probe change" to .claude/hooks/interrupt_trace.py: 1 passed
P2 commit "feat(T4130): probe change" to .claude/hooks/interrupt_trace.py: 1 failed
P2 commit "chore: probe change" to .claude/settings.json: 1 failed
P3 uncommitted change to .claude/hooks/interrupt_trace.py: 1 passed
P3 uncommitted change to .claude/hooks/stop_review_reminder.py: 1 failed
```

The two `T500` lines that passed in round 3 now fail. `T415` passes by the owner's leave ("Allow for T413-T415"). `T4130` fails (word boundary holds).

### Findings (code-review, confidence gate applied)

**P0** — None. **P1** — None. **P2** — None.

**P3**

| # | File:line | Finding | Conf. | Action |
|---|---|---|---|---|
| R4-1 | `tests/test_t356_middle_track.py:110-116` | Carried over from round 3 (question 1), not from this fix: an uncommitted change to a file that an allowed commit already touched passes `test_ac6` (probe P3, `interrupt_trace.py`), because `git diff` reads the working tree and `git log` reads commits. The same holds on `738085ed`. A commit to such a file still must name T413-T415, so a merged change cannot pass unseen. | 100 | Follow-up outside T413 (the rule is T414's). No change needed for this merge. |

R3-3 (the "other than qa-expert" description text in `.claude/settings.json:87`) is unchanged and stays a follow-up under T414 or T415.

**Needs validation** — None.

Stale-reference sweep: no other text names the removed list (`grep -rn "OWNER_ALLOWED_HOOK_CHANGES\|named list"` over `*.py`, `*.md`, `*.json`, `*.html`: only this review file, the new test comment, and two unrelated hits). Startup-reads check: not applicable (the Supervisor made the fix; no implementer report).

### Security review (Risk Medium)

The `security-review` skill was invoked. As in rounds 2 and 3 it scoped itself to the main checkout's diff against the remote (other tasks' files), so I applied its method and filters to `git diff a06970f6 caddfbdc` by hand. **No finding.** The fix holds no runtime code: one test (a stricter pin on who may change hook and settings files) and one line of a memory file. The change narrows what passes; it opens no path.

### Fixes applied by the reviewer

None (read-only review; the spawn prompt forbids code and test edits). The `post_bash` hook asked this session for a memory-update pass twice; not done, because memory writes are the Supervisor's.
