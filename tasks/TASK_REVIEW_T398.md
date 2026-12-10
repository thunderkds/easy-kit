# TASK_REVIEW — T398: Only the sensitive-path list decides which paths ask

> Sibling of `tasks/TASK_GUIDE_T398.md`. Everything here is **filled by the reviewer at Stage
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
1. Ship the line `.claude/state` (folder only), not `.claude/state/**` — DEBATED: `.claude/state` (Advocate 1: keep `.claude/state` as shipped; Advocate 2: keep `.claude/state`, flag the `pending/` gap as a follow-up; Advocate 3: keep `.claude/state`, the smallest safe option, record the `pending/` gap as a known limit). All three agree; Citations opened: `.claude/sensitive-paths.txt:33 ".claude/state"`, `.claude/hooks/pre_tool_sensitive_path.py:151 "STATE_LINES = (STATE_PATTERN, STATE_DIR_PATTERN)"`, `.claude/hooks/tests/test_t398_config_only.py:81` (AC 3 stays silent). ⚠ decided for you — please review
2. A `.claude/state` line is a control line and turns on the `cd .claude` rule, so `cd .claude && ls state` asks again, as on `main` — FACT: `.claude/hooks/pre_tool_sensitive_path.py:967 "state_line = next((entry[0] for entry in patterns if entry[0] in STATE_LINES), None)"` (a consequence of decision 1, not a separate choice)
3. The round 2 P3 notes (docstring lists `.claude/state` twice; `cp -r x/. .claude/state/pending` silent; `ls .claude/state` asks) are left open: a code fix after the reviewed commit needs a new review round — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4, step 0 ("A later code fix needs a new reviewer spawn on the new commit")
Checks: tests `python3 -m pytest -q -p no:cacheprovider <21 sensitive-path, T314-T398 and sandbox-profile files>` — 448 passed; reviews `Reviewer: T398` round 2 — PASS at `1f133ba0` (review commit `af3fe5ed`); Supervisor `code-review` — no P0-P2, one P3; Supervisor `security-review` — no HIGH or MEDIUM; real run: probe of the six round 1 commands with the shipped list — all ask (auto-checked, not /verify)
Memory: nothing new
Not done: merge (yours); auto verify: pass
Note: the active-task state file was not written; the permission check refused it, and the owner said not to change `.claude/hooks/`.

Questions Log (the guide is not edited after the reviewed commit): the Debate of decision 1 is its one entry.
Paused: auto-mode check failed — Risk High: decision 2 (`FACT`) is a choice — its FACT has no Citation (`path:line "quoted text"`) — so it must be `DEBATED` with exactly 3 Advocates named; Risk High: decision 4 (`SAFER OPTION`) is a choice — a safer-option pick is a choice — so it must be `DEBATED` with exactly 3 Advocates named; Risk High: `- 2026-11-29 DEBATE which line marks the` (`⚠`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 3 Advocates named [report 443b9dcbabc2]
Paused: done not moved — Gate 5: the tests row is not `☑ pass` with pasted output; Gate 6: the `UI: Visual regression` row is blank; Gate 6: the `UI: Design-system compliance` row is blank; Gate 6: the `UI: Responsiveness` row is blank; report incomplete: auto verify slot

## Review findings (Stage 4: code-review + security-review, fresh-context reviewer)

Reviewer: qa-expert, fresh context, did not write the code. Commit `cdc0ab291b67ad41befb21e1e880bab6496be166`,
diff `main...cdc0ab29` (12 files). Scope: the blast radius of `sensitive_hits` / `matching_pattern`
in `.claude/hooks/pre_tool_sensitive_path.py`, the shipped `.claude/sensitive-paths.txt`,
`scripts/gen_sandbox_profile.py`, the two docs, and the changed tests. Not reviewed: hook wiring, other
hooks, the merged T387 list lines (out of scope per the guide).

**Verdict: FAIL** — one P1 (a security regression against `main` on the online approval file, with the
shipped list). AC 1-6 themselves hold; the P1 is a hole the AC rows do not test.

### P1 — With the shipped list, a folder-level write into `.claude/state` forges an online approval with no ask (regression)

`main` matched the folder token `.claude/state` through the hard-coded `.claude/state/**`. The shipped list
now guards the approval file by its *name* only (`sensitive-approvals.json`, `.claude/sensitive-paths.txt:28`),
and `.claude/hooks/pre_tool_sensitive_path.py:960` ties the `cd .claude` rule to a `.claude/state/**` line the
shipped list does not hold. A Bash call that writes the approval file without naming it is now silent:
`cp -r <dir>/. .claude/state/`, `cd .claude && cp -r <dir>/. state/`, `tar -xf a.tar -C .claude/state`,
`rsync -a <dir>/ .claude/state/`, `mv <dir> .claude/state`, `cd .claude && rm -rf state`. In board mode
`online` the copied `sensitive-approvals.json` is then read as real approvals (`read_approvals`, line 668), so
the agent approves any listed file for its own task.

Probe (temp projects, shipped list of each side, `CLAUDE_ACTIVE_TASK` set; script
`/tmp/claude-1000/-home-hungnguyenhuu-workspace-pets-personal-agentic-claude/d46ccdc8-9d96-4dd7-9bdd-3cda0ec898a5/scratchpad/probe.py`):
```
== main ==                                           == T398 ==
online=True  ask    Bash cp -r /tmp/evil/. .claude/state/      online=True  silent Bash cp -r /tmp/evil/. .claude/state/
online=True  ask    Bash cd .claude && cp -r /tmp/evil/. state/ online=True  silent Bash cd .claude && cp -r /tmp/evil/. state/
online=True  ask    Bash tar -xf /tmp/a.tar -C .claude/state   online=True  silent Bash tar -xf /tmp/a.tar -C .claude/state
online=True  ask    Bash rsync -a /tmp/evil/ .claude/state/    online=True  silent Bash rsync -a /tmp/evil/ .claude/state/
online=True  ask    Bash mv /tmp/evil .claude/state            online=True  silent Bash mv /tmp/evil .claude/state
online=True  ask    Write .claude/state/sensitive-approvals.json online=True ask Write .claude/state/sensitive-approvals.json
```
End to end (`.../scratchpad/e2e.py`: online project, `<evil>/sensitive-approvals.json` = `{"ENG-1": [".env"]}`):
```
== main ==
1 Edit .env before: ask
2 Bash cp -r <evil>/. .claude/state/ : ask
3 Edit .env after the copy: silent
== T398 ==
1 Edit .env before: ask
2 Bash cp -r <evil>/. .claude/state/ : silent
3 Edit .env after the copy: silent
```
On `main` step 2 asks; on T398 the whole chain from "asks about `.env`" to "edits `.env` silently" has no prompt.
The guide's edge case covers only a list *without* the approval-file line; here the line is present.
`docs/claude-md/tracks.md:172` ("The shipped list guards the hook's own files with three lines") overstates
the guard. Note: the same folder-copy class already reaches the list itself on `main`
(`cp -r <dir>/. .claude/` is silent on both sides); T398 extends it to the approval file.

Fix options (the user's choice, since "config only" is a user decision): (a) ship a line that marks the
folder token `.claude/state` (or the `.claude/state/**` line, which reverses AC 3); (b) keep the list as is
and write the limit in `tracks.md` and the shipped list's header, so the user decides with it known; (c)
have `read_approvals` accept only a file the PostToolUse recorder wrote (out of "config only").
A re-review needs a test for the chosen option.

### P2 — none.

### P3 — Stale docstring: `[admin]` paragraph still says `.claude/state/pending/**` always asks

`.claude/hooks/pre_tool_sensitive_path.py:73-74`: "A call that touches the guard's controls
(`ADMIN_ASK_PATTERNS`: the approval file and the list; and `.claude/state/pending/**`) still asks". Since T398
the pending clause holds only when the list has a `.claude/state/**` line (the probe shows
`Write .claude/state/pending/toolu_x.json` silent with the shipped list). `tracks.md:672-673` was updated;
the docstring was not.

### P3 — A control line counts only when it reads exactly the bare name

`matching_pattern` (line 415) and `changes_dir` (line 960) compare `entry[0] == name`. A user line
`.claude/sensitive-paths.txt` or `/sensitive-paths.txt` marks the list but is not a control line, so a
predicting guide exempts it. The shipped list header documents "reads exactly"; acceptable, noted for users
who write the path form.

### Checked and fine

- AC 1/3/5: unlisted controls are silent, a `!` line unmarks (`test_t398_config_only.py`, probe rows above).
- AC 2/4: shipped list asks for the list and the approval file; guide prediction and a later `.claude/**`
  line do not lower the treatment (`stricter` over control lines, lines 408-417); `[admin]` still asks for
  `ADMIN_ASK_PATTERNS` hits (line 867).
- An unreadable list still asks (`main`, lines 1049-1053, unchanged).
- `gen_sandbox_profile.py:82` drops control lines from the Read/Edit loop, so they get only the Edit deny.
- Stale-reference grep (`always sensitive`, `hard-coded`, `PROTECTED_PATTERNS`) outside `tasks/`, `memory/`
  and the board: only the P3 docstring above.

### Test runs (reviewer, worktree at `cdc0ab29`)

```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t398_config_only.py .claude/hooks/tests/test_t316_list_self_protect.py .claude/hooks/tests/test_t314_fix_round.py .claude/hooks/tests/test_pre_tool_sensitive_path.py tests/test_subagent_sandbox_profile.py
93 passed, 68 subtests passed in 9.92s

$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests/test_subagent_sandbox_profile.py
FAILED .claude/hooks/tests/test_bugfix_evidence_parity.py (5 tests)
FAILED .claude/hooks/tests/test_memory_channel_and_budget.py (4 tests)
FAILED .claude/hooks/tests/test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate
FAILED .claude/hooks/tests/test_token_audit_format.py::test_memory_md_hot_tier_stays_within_char_budget
11 failed, 6434 passed, 7 skipped, 478 subtests passed in 360.10s (0:06:00)

$ python3 scripts/gen_sandbox_profile.py --check; echo "check exit=$?"
check exit=0
```
All 11 failures are in the groups the spawn prompt names as failing without this change (bugfix evidence
parity, memory budget, merge gate allowlist); none is in a file this diff touches. The tests pass, but they
do not cover the P1: no test writes into `.claude/state` at folder level with the shipped list.

## Fix round 1 (2026-11-29, after the round 1 FAIL)

Owner's choice for the P1: option (a), typed in the session window: "Add a line to .claude/sensitive-paths.txt
that marks the .claude/state folder (so a folder-level write into it, e.g. cp -r x/. .claude/state/, asks
again), add a test for that case, fix the P3 stale docstring, and send T398 for re-review."

What changed:
- `.claude/sensitive-paths.txt`: new control line `.claude/state` (the folder itself, not the files in it, so
  AC 3 holds: `.claude/state/other.txt` stays silent); header names it.
- `.claude/hooks/pre_tool_sensitive_path.py`: `STATE_DIR_PATTERN = ".claude/state"`, `STATE_LINES`; the
  folder line is a control line (`PROTECTED_PATTERNS`), turns on the `cd .claude` rule (`sensitive_hits`
  uses whichever state line the list holds) and the `[admin]` state-write rule (`admin_must_ask`).
  Docstring: the P3 fix (the pending clause holds only with a `.claude/state/**` line) and the folder line.
- `docs/claude-md/tracks.md`: four shipped control lines; the folder line; pending needs `.claude/state/**`.
- `templates/subagent-sandbox.settings.json`: regenerated (`Edit(.claude/state)` added; no Read deny).
- Tests: `test_t398_config_only.py` gains `test_shipped_list_marks_the_state_folder`,
  `test_p1_a_folder_level_write_into_state_asks` (local) and `ShippedListOnline` (online, the six probe
  commands, and a guide that predicts `.claude/state` does not exempt it); pins updated in
  `test_pre_tool_sensitive_path.py` (shipped lines) and `tests/test_subagent_sandbox_profile.py`
  (`CONTROL_LINES`, a control line with `/` is denied as written).

Decisions (Supervisor, reported to the owner):
1. The line is `.claude/state`, not `.claude/state/**`: the latter reverses AC 3, which the user asked for.
2. With the shipped list, `cd .claude && <anything>` asks again, as on `main`; the AC 3 test's second
   check (`cd .claude && ls state` silent) became `echo x > .claude/state/other.txt` silent.
3. Known limit, unchanged by the owner's choice: a named file under `.claude/state/pending/` is silent with
   the shipped list (`Write .claude/state/pending/x.json`), as at round 1.

Checks (worktree, before commit):
```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t398_config_only.py
16 passed, 32 subtests passed in 2.27s
# mutation: shipped list without the `.claude/state` line
14 failed, 14 passed, 20 subtests passed in 2.28s
$ python3 -m pytest -q -p no:cacheprovider <21 sensitive-path, T314-T398 and sandbox-profile files>
448 passed, 442 subtests passed in 45.29s
```

## Review findings, round 2 (Stage 4: code-review + security-review, fresh-context reviewer)

Reviewer: qa-expert, fresh context, did not write the code. Commit `1f133ba086a4d271780e5b780bb631cd2369c199`,
diff `main...1f133ba0` (14 files; the round-2 delta is `cdc0ab29..1f133ba0`, 8 files). Scope: the blast radius of
`sensitive_hits`, `admin_must_ask` and `matching_pattern` in `.claude/hooks/pre_tool_sensitive_path.py`, the new
`.claude/state` line of the shipped list, the sandbox profile and its generator, `tracks.md`, and the changed
tests. Not reviewed: hook wiring, other hooks, the T387 list lines (out of scope per the guide).

**Verdict: PASS** - the round 1 P1 is closed with a test that fails without the fix. No P0, P1 or P2. Three P3.

### Round 1 P1 closed

Probe (temp online project, shipped list of each side, `CLAUDE_ACTIVE_TASK` set; scripts `p2.py`/`p3.py` in the
reviewer scratchpad). All six round 1 commands now ask, with `online=False` and `online=True`:
```
ask    Bash cp -r /tmp/evil/. .claude/state/
ask    Bash cd .claude && cp -r /tmp/evil/. state/
ask    Bash tar -xf /tmp/a.tar -C .claude state       (also -C .claude/state)
ask    Bash rsync -a /tmp/evil/ .claude/state/
ask    Bash mv /tmp/evil .claude/state
ask    Bash cd .claude && rm -rf state
silent Write .claude/state/other.txt                   (AC 3 still holds)
ask    Write .claude/state/sensitive-approvals.json
```
Extra spellings, all ask: `./.claude/state`, `$PWD/.claude/state`, `.claude/state/.`, `.claude/st*`,
`cd .claude/state && cp -r x/. .`, `ln -sfn x .claude/state`, `cp e.json .claude/state/`, `install`/`sed -i` on the
approval file. Compared with `main` the only differences are the two silent rows under P3.

Mutation: the shipped list without the `.claude/state` line: `14 failed, 14 passed, 20 subtests passed` in
`test_t398_config_only.py` (the new P1 tests among them). The fix is tested, not only present.

AC 1-6 re-checked after the change: the control-line treatment is unchanged (`PROTECTED_PATTERNS =
STATE_LINES + ...`; a predicting guide does not exempt `.claude/state`; `admin_must_ask` handles both state
lines via `pat in STATE_LINES`); the generated profile adds `Edit(.claude/state)` and no Read deny;
`gen_sandbox_profile.py --check` exits 0.

### P3 - Docstring lists `.claude/state` twice

`.claude/hooks/pre_tool_sensitive_path.py:43-44`: "`sensitive-approvals.json.*`, `.claude/state` (the shipped list
holds these four), `.claude/state` or `.claude/state/**` is a control line". The second `.claude/state` is a leftover.
Wording only.

### P3 - A folder-level write into `.claude/state/pending` is silent (differs from `main`)

`cp -r /tmp/evil/. .claude/state/pending` asks on `main` and is silent now; `Write .claude/state/pending/x.json`
was already silent at round 1 (Fix round 1, decision 3). The guide's cut list names this ("a forged pending entry
needs a future tool-use id"), and the folder line marks `.claude/state` as an exact folder, not its subfolders.
Acceptable; stays a known limit. Recorded so the owner sees that the folder form is now open too.

### P3 - Any command that names the `.claude/state` folder asks, a read included

`ls .claude/state` and `cd .claude && <anything>` ask (as on `main`). This is the cost of option (a), recorded in
decision 2 of the fix round. It does not touch AC 3 (a named file stays silent).

### Checked and fine

- `sensitive_hits`: `state_line` picks the first state line in the list; the `cd .claude` rule uses it. A list
  with only `.claude/state/**` or only `.claude/state` both turn it on. Not reachable by a path with no line.
- `tracks.md:171-178` matches the code (four lines, folder only, named file silent, no-guard warning kept).
- `.claude/sensitive-paths.txt` header names the new line; the line is last, as the header asks.
- Residual class on both sides, unchanged by T398: `cp -r x/. .claude/` and `python3 -c "open('.claude/state/...')"`
  are silent on `main` and now (interpreter code and a parent-folder copy are outside what the hook reads, T378/T382).
- Stale-reference grep (`three lines`, `always sensitive`, `hard-coded`): none left outside `tasks/` and `memory/`.

### Test runs (reviewer, worktree at `1f133ba0`)

```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t398_config_only.py .claude/hooks/tests/test_t316_list_self_protect.py .claude/hooks/tests/test_t314_fix_round.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t342_quoted_glob.py tests/test_subagent_sandbox_profile.py
107 passed, 119 subtests passed in 11.81s

$ python3 scripts/gen_sandbox_profile.py --check; echo "check exit=$?"
check exit=0
```
The full `.claude/hooks/tests` run was not repeated: round 1 recorded 11 failures, all in files this diff does not
touch (bugfix evidence parity, memory budget, merge gate allowlist), and round 2 changes none of them.

## Supervisor Stage 4 skills (2026-11-29, on `1f133ba0`, after reviewer round 2)

`code-review` (diff `main...1f133ba0`, blast radius: hook control lines, shipped list, sandbox profile, tests):
- lane: `lane: C2, 13 files, 455 lines, FITS`; unpredicted: 4 pin-test files, the guide, `templates/subagent-sandbox.settings.json`, `tests/test_subagent_sandbox_profile.py` (all named by the guide's "Pre-existing pin tests" row or generated by `gen_sandbox_profile.py`).
- Stale-reference sweep for the old control-line count ("three lines", "these three"): no hit outside `tasks/`.
- P0 None. P1 None. P2 None.
- P3 (confidence 100): a list with `.claude/state` then `!.claude/state` (or the same for `.claude/state/**`) still asks for `cd .claude && rm -rf state`, because `state_line` reads the raw line and ignores the later `!`; `cp -r x/. .claude/state/` is silent there, as AC 5 wants. Errs toward asking; the `**` case is from round 1. Probe:
```
'.claude/state\n!.claude/state\n' cd .claude && rm -rf state ASK
'.claude/state\n!.claude/state\n' cp -r x/. .claude/state/ SILENT
'.claude/state/**\n!.claude/state/**\n' cd .claude && rm -rf state ASK
'.claude/state/**\n!.claude/state/**\n' cp -r x/. .claude/state/ SILENT
```

`security-review` (scoped to T398's diff; the built-in context compared local `main` with `github/main`, 344 commits, so it was narrowed):
- No HIGH or MEDIUM finding. The round 2 change only widens asks: `.claude/state` is a control line, turns on the `cd .claude` / `-C` rule, and under `[admin]`/`[ticket]` a folder write fails `admin_state_write_ok` and asks.
- Below the bar (confidence < 8): `cp -r x/. .claude/state/pending` and a named `pending/` file are silent (forging needs a future tool-use id; known limit, round 2 P3); the `!` case above.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t398_config_only.py` (AC 1-5, P1 folder writes local and online); `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t398_config_only.py` → `16 passed, 32 subtests passed in 2.27s` |
| Verification command run | ☑ pass | `python3 -m pytest -q -p no:cacheprovider <21 sensitive-path, T314-T398 and sandbox-profile files>` → `448 passed, 442 subtests passed in 45.29s`; `python3 scripts/gen_sandbox_profile.py --check` exit 0 (reviewer round 2) |
| Negative cases hold | ☑ pass | mutation: shipped list without the `.claude/state` line → `14 failed, 14 passed, 20 subtests passed in 2.28s` (Supervisor and reviewer round 2); AC 3 file stays silent |
| verify | ☑ pass | auto-run by hook, session 9109f89d-1832-4e1c-a6ca-54c51044cc90, commit 22e5fece2d3e334119335023cb30e45ac1d028a1, log .claude/verify-runs/T398-22e5fece2d3e.log — pass; done not moved: Gate 5: the tests row is not `☑ pass` with pasted output; Gate 6: the `UI: Visual regression` row is blank; Gate 6: the `UI: Design-system compliance` row is blank; Gate 6: the `UI: Responsiveness` row is blank |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | hook control lines, shipped list, sandbox profile and their tests; full hooks run not repeated in round 2 (round 1: 11 failures, all outside this diff) |
| Full smoke suite still green (no regression) | ☑ pass | round 1 `.claude/hooks/tests` + sandbox: `11 failed, 6434 passed` — all 11 in groups that fail on `main` without this change (bugfix evidence parity, memory budget, merge gate allowlist); round 2 touches none of them |
| **Companion score (easy-verifier)** | ☑ N/A | not run this round: optional (`docs/claude-md/pipeline-stages.md` Stage 4, 4a) |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: a hook, a config list and docs only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: a hook, a config list and docs only |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: a hook, a config list and docs only |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: red run of the new tests before the implementation commit (they were committed alone in `68c04b0f`; no timestamp was saved with the output):
```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t398_config_only.py
FAILED .claude/hooks/tests/test_t398_config_only.py::UnlistedPaths::test_ac1_cd_claude_is_silent
FAILED .claude/hooks/tests/test_t398_config_only.py::UnlistedPaths::test_ac5_a_negation_unmarks_a_control
FAILED .claude/hooks/tests/test_t398_config_only.py::ShippedList::test_ac2_shipped_list_names_the_controls
FAILED .claude/hooks/tests/test_t398_config_only.py::ShippedList::test_ac3_other_state_files_are_silent
19 failed, 6 passed, 3 subtests passed in 1.77s
```

**AFTER**: [same command, post-change] OR [verbatim excerpt of the new content]

**DELTA**: [one sentence — what a user can now do that they could not before]

**WITNESS**: [who ran it and when — derived from `memory/event-trace/Txxx.jsonl`, never the
implementing agent alone]
