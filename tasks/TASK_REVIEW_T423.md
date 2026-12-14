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
6. One retry per code: `--retry` also refuses when any `<ID>-<sha12>.retry.log` names a commit of the same code, not only the blocked commit — FACT: tasks/TASK_GUIDE_T423.md:63 "for the same blocked code starts nothing (exit 1)"
7. The pins of T306 (4 hand steps) and T403 / `test_auto_verify_skip_pass.py` (a test-only SKIP stays `blocked`) are moved, each docstring says why; `test_t189_ac6` gains the read-only `ls-files` — RULE: `tasks/TASK_GUIDE_T423.md` § Requirement ("Pins this ticket moves", all four listed since fix round 1, R1-12)
8. The hook's test run uses its own interpreter (`sys.executable`), and an interpreter with no pytest is `blocked` — DEBATED: `sys.executable` plus a pytest check (Advocate 1: keep `sys.executable`, add a test that pins it; Advocate 2: `sys.executable` plus a pytest pre-check that maps a missing pytest to `blocked`, and log the interpreter; Advocate 3: `sys.executable` plus the pytest check, and also map pytest exit codes 2-5 to `blocked`). Exit codes 2-5 stay `fail`: a collection error is a broken test, and Decide rule 2 picks the smaller change. ⚠ decided for you — please review
9. Review round 1 R1-1 (P1) fixed: the hook moves out what the call created before the tests run, and writes `blocked` without running anything when the checkout is not the commit (an uncommitted tracked change other than the result file, or an untracked test file or pytest config from before the run) — RULE: `tasks/TASK_GUIDE_T423.md` § Requirement (the owner's hard rule: "it must still refuse when review, verify or tests have not passed")
10. R1-2, R1-3, R1-4, R1-5 (tests for M4, M7, M9, M14, own-worktree retry), R1-8 (doc: the test run has its own time limit), R1-9 (no folder removed), R1-10, R1-11, R1-12 and the destination-link lead fixed — RULE: `docs/claude-md/tracks.md` `### Admin tag` ("A `fail` starts a **fix round** (T368)")
11. R1-6 kept as the guide says: any untracked `skills/verify*` is moved before the call, the log names it — RULE: `tasks/TASK_GUIDE_T423.md` § Acceptance Criteria (AC 3: "An untracked `skills/verify*` or `.claude/commands/verify*` present before the call is moved the same way first")
12. R1-7 kept: a file another session creates in the checkout during the run is moved, and the log names it — RULE: `tasks/TASK_GUIDE_T423.md` § Edge Cases (4: "it is moved, not lost, and the log names it")
13. R1-13 and R1-14 kept: the hook's test run keeps `CLAUDE_AUTO_VERIFY_RUN=1` and runs the same commands the headless run is asked to run, so it gets the verdict that run would get (the 2 `test_plugin_names.py` tests and the live-board test fail under it in both) — FACT: .claude/hooks/stop_auto_verify.py:85 "log. The headless session's own Stop hooks see CLAUDE_AUTO_VERIFY_RUN=1 and do nothing, and `--start`"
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

---

## Review round 1

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..fef0857e` on `feat/t423-verify-run` (code last changed in `1469ee94`), in `../wt-T423`
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R1-1), 0 P0.** 7 P2, 6 P3.

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` could not be called and the trace will show no such call from this agent. I did both reviews by hand: the phases of `skills/code-review/SKILL.md` (scope, reachability, stale-reference sweep, the always-on personas plus security, adversarial and over-engineering), and a security pass over the new command run, the file move and the record reader. The Supervisor must decide whether the gate that reads the trace accepts that.

Lane check: `python3 scripts/lane_check.py tasks/TASK_GUIDE_T423.md 210c059a...fef0857e` printed `lane: C2, 10 files, 962 lines, EXCEEDS (lines 962 > 500); unpredicted: …` (the guide has no Files to Change list, so every file is "unpredicted"). Warn-only.

Scope: `.claude/hooks/stop_auto_verify.py`, `.claude/hooks/lib/verify_record.py`, `.claude/hooks/lib/auto_closeout.py`, the 5 test files of the diff, `docs/claude-md/tracks.md`, and the readers of the run record (`pre_bash_block_unsafe_merge.py:814`, `:2752`, `:2834`, `verify_record.auto_row_confirmed`; all go through `record_confirms_pass`; the gate file is not in the diff). Not reviewed: the rest of the gate, the close-out beyond `record_gaps`.

Probes: 4 files under the reviewer's scratch folder, run against the hook copy of `fef0857e` with the fixtures of `test_t423_verify_run.py` (`T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider <file>`). Nothing in the worktree was changed. A probe asserts the behaviour the guide or the hard rule wants, so a FAILED probe is a finding. Result: 22 probes, 8 failed (R1-1 to R1-4, R1-6, R1-9 below), 14 passed.

### What holds (checked, with the probe or control)

- Hard rule, SKIP on a branch with a runtime file: stays `blocked`, the tests are not run, the record says `blocked` (probe `test_pe_a_skip_with_a_runtime_file_and_passing_tests_never_runs_the_tests`: passed; mutant M2 "run the tests on any SKIP" is killed by the task's tests).
- `record_confirms_pass` on `tests-pass`: needs the full-hash `base`, an ancestor of the commit and of the default branch, and a test-only `base..commit` with a test path. The same record re-pointed at a later commit that adds a runtime file is refused; an unknown verdict word is refused (probe `test_pe_gate_allows_…`: passed; mutants M1 and M15 killed). Every reader of the record goes through this function. A forged `tests-pass` needs more than a forged `pass`, so the diff adds no new way to forge a record.
- `--retry`: one run per code. Held for: the blocked row not committed; committed before the retry; the retry's row committed after it; 6 `--retry` calls at once (exit codes `[0, 1, 1, 1, 1, 1]`, 2 `claude` calls in all); a hand-typed `auto-run by hook … ☐ blocked` row (one run, then refused); minimal track (`verify:` line, both the pass and the second-blocked case, a user's line, no line); the task's own worktree with the lock in the main checkout; a task not at Ready for Review; an unknown ID; a `fail` written by the hook's own test run (neither `--retry` nor `--start` starts). Usage errors exit 2 before any project lookup.
- `move_out`: a tracked file the run edited and an ignored file stay; a symlink the run created is moved as a link and its target outside the checkout is untouched; nothing is deleted (mutant M5 killed).
- `run_tests`: argv lists, no shell; the commands are built only from paths that passed `SAFE_PATH` and start with `tests/` or `.claude/hooks/tests/`, so no path can add an option or a second command. The time limit gives `☐ blocked` and the process group is killed (probe `test_q2`, 3 of 3 runs clean after one first run that still listed the child 0.5 s after the row was written; not reproduced, not claimed).
- Docs: no wording about the 4 hand steps is left in `AGENTS.md`, `site/`, `templates/`, `skills/`, `agents/`, `docs/claude-md/` (grep for `unwritten state`, `reset the hook`, `delete that run's log`, `e5c0e26`, `in these steps`, `step 4 below`: only two unrelated hits about the `Not done:` slot in the hook). `### Admin tag` keeps every T306 rule that the guide says stays.
- Moved pins: `test_t306` (guide, "Pins this ticket moves"), `test_t403` AC 3 (the same list), `test_auto_verify_skip_pass.py` (`tests/conftest.py` leaves `OUTSIDE`; the case is still pinned by `test_t403` AC 3 `[tests/conftest.py]`, which asserts no `no runtime surface` note), `test_t189_ac6` (`ls-files` joins the read-only set). No other assertion is loosened. See R1-12 for the citation of the last two.

### P0 — Must fix

None.

### P1 — Should fix before merge

**R1-1. A `tests-pass` is written, and the merge gate allows the merge, for a commit whose own test fails: the hook runs the tests on the working tree and records the result against `commit <sha>`.** `.claude/hooks/stop_auto_verify.py:784-793` (`run()`), `:549-593` (`run_tests`). Confidence 100.
The two halves of the proof read different content. `test_only_change` and the gate's `record_confirms_pass` read the committed range `base..commit`. `run_tests` runs `pytest` in the checkout, with whatever is there: an uncommitted edit of a tracked test, an untracked helper or `conftest.py` that was never `git add`ed, or a file the headless call itself left (the created files are moved only after the test run, `:796-798`; the guide's Approach 2 says "after the run (and after the test run)").
Scenario: the Supervisor fixes a failing test in the worktree, forgets to commit the fix (or commits the test and forgets `git add` for the helper it imports), moves the task to Ready for Review and starts the run. The run answers SKIP, the hook's tests pass on the working tree, the row says `☑ pass … tests run by hook (…) — pass` for the commit that still fails, the close-out can move the row to Done and `[admin]` merges the failing commit. Before T423 this input ended `☐ blocked`. This is the owner's hard rule: the hook "must still refuse when … tests have not passed".
Probe (`test_review_probes2.py::test_q1…`, FAILED as a finding):

```python
project, checkout, env, _ = t._task(tmp_path, {"tests/test_bad.py": t.BAD_TEST})
(checkout / "tests" / "test_bad.py").write_text(t.GOOD_TEST, encoding="utf-8")  # not committed
tav._stop(project, env)
result, notes = tav._wait_row(checkout)
```

Printed: `row: ☑ pass | tree exit 0 | committed exit 1` and `gate: ('allow', '')` (`tav._merge`, `git merge feat/t951`; "committed exit" is `pytest tests/test_bad.py` after `git stash` of the edit).
Second probe, the file the call left (`test_pc_a_file_the_model_call_left_does_not_decide_the_test_run`): the stub `claude` writes a root `conftest.py` that marks every test `skip`; the committed test is `assert False`; the row is `☑ pass … tests run by hook (python3 -B -m pytest tests/test_bad.py) — pass`.
A model PASS has the same weakness today (the model also runs in the working tree), but that is a model's judgement; this is the first pass the hook decides by itself and signs with a commit hash.
Action: before `run_tests`, (a) move the files the call created (a second `untracked` / `move_out` step, as the Approach says); (b) write `blocked` with a reason when the working tree is not the commit for the test run: any tracked change other than the file that holds the result (`git diff --name-only HEAD`, read-only) or any untracked, not ignored file under `tests/`, `.claude/hooks/tests/`, or named `conftest.py` / `pytest.ini` / `pyproject.toml` / `tox.ini` / `setup.cfg`. Add both probes as red tests. If the owner accepts the working-tree run instead, that is an owner decision to record, not a default.

### P2 — Recommended

**R1-2. Test output that is not UTF-8 crashes the run: no verdict, no record, no row, and neither `--start` nor `--retry` can start again.** `stop_auto_verify.py:575-579` (`text=True` on the `Popen`, strict decode in `communicate`). Confidence 100.
Probe (`test_review_probes3.py`): the branch changes `tests/test_x.sh` = `printf '\377\n'; exit 0`. The log ends with `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0`, the row stays `☐ pass / ☐ fail / ☐ N/A`, `--start` prints `a run for commit 0f78faadbbfb already started`, `--retry` prints `its result is not the hook's own `blocked` result for this code — nothing started`. It fails closed (no pass), but it brings back the hand step that item 4 removes (delete the log), and the files the run created are not moved. Any uncaught exception in `run_tests` has the same end.
Action: read bytes and decode with `errors="replace"`; wrap the test run so that any exception is `blocked` with its type as the reason.

**R1-3. One file name that is not UTF-8 switches the whole move off.** `stop_auto_verify.py:599-607` (`untracked` uses `vr._git`, `text=True`), `:797-798`. Confidence 100.
Probe (`test_pd_a_non_utf8_file_name_does_not_switch_the_move_off`): an untracked `caf\xe9.txt` is in the checkout before the run; the stub creates `junk.txt`. Log: `untracked files not read (git) — nothing will be moved`; after the run `git status` still shows `?? junk.txt`. With such a name created during the run, `untracked(checkout)[1]` is `None` after the run and `(now or set()) - before` moves nothing and prints nothing. The pre-flight move of a stray `skills/verify/` (the cause of the two "no single verdict line" runs in item 4) is off too. Nothing is lost; AC 3 does not hold.
Action: read the `ls-files -z` output as bytes (`os.fsdecode`), and print a line when the read after the run fails.

**R1-4. `bash <suite>` is looked up on PATH from the checkout; decision 8's own reason covers it.** `stop_auto_verify.py:568-575` (only `python3` is replaced). Confidence 100.
Probe (`test_pc_bash_is_not_looked_up_in_the_checkout`): `tests/test_x.sh` is `exit 1`, an untracked `bash` that exits 0 lies in the checkout, PATH starts with `.` (the same set-up as the task's own `python3` test). Row: `☑ pass … tests run by hook (bash tests/test_x.sh) — pass`. Low likelihood (a PATH with `.`), but `memory/learnings.md` records the rule for `python3` only.
Action: resolve `bash` once with `shutil.which` against a PATH without relative entries (or refuse a result inside the checkout), `blocked` when there is none.

**R1-5. Tests do not pin four things the report claims (mutants survive the 37 tests).** `.claude/hooks/tests/test_t423_verify_run.py`. Confidence 100. Controls on a `git archive fef0857e` copy, one byte-changing edit each, `pytest -x` on the task's test file:

| Mutant | Result | What is not pinned |
|---|---|---|
| M4: drop the `.retry.log` scan in `retry_due` (`:378-388`) | `37 passed` | decision 6: one retry per code when the blocked row is committed **before** the retry (the retry then names a new commit and would get a new lock name). `test_ac4_retry_after_the_retry_was_committed…` (`:342`) is caught by the exclusive log alone. The reviewer's `test_review_probes4.py` passes on the real hook and fails on M4 |
| M9: keep the bare `python3` (`:570`) | `37 passed` | decision 8. `test_ac1_the_hook_runs_the_tests_with_its_own_interpreter` (`:155`) asserts only the `python: …` log line; the planted `python3` exits 0, so both interpreters give a pass |
| M7: `record_gaps` refuses `tests-pass` again | `37 passed` | `test_ac1_a_closed_out_tests_pass_is_not_refused_by_the_close_out` (`:186`): the close-out stops earlier (`report incomplete: Memory:`), so `record_gaps` never runs |
| M14: a timeout is `fail`, not `blocked` | `37 passed` | AC 1 "a command that cannot start or times out: `☐ blocked`" has no test (nor has "cannot start") |
| M13: no single merge-base still writes the pass row | `37 passed` | the `blocked` at `:791-793` (the gate refuses the record without `base`, so this is defence in depth) |

Also without a test in the task's file, though AC 4 names them: `--retry` on the minimal track and from the task's own worktree (both work: reviewer probes `test_pa_*`, `test_pb_*`).
Action: add those tests; make the planted `python3` exit 1 (or write a marker file) so M9 goes red; give the close-out fixture a complete report.

**R1-6. The pre-flight move takes any untracked path that starts with `skills/verify`, not only the skill that shadows `/verify`.** `stop_auto_verify.py:596`, `:655-656`. Confidence 100.
Probe (`test_pd_a_wip_skill_whose_name_only_starts_with_verify_stays`): an untracked `skills/verify-claims/SKILL.md` that was there before the run is moved to `.claude/verify-runs/<log>.created/`, a folder git ignores, on every run in that checkout. The guide's AC 3 does say `skills/verify*`, so the code follows the guide; but only `skills/verify/…` and `.claude/commands/verify.md` (or `verify/`) shadow the built-in, and AC 3 also says other untracked files present before the run are left.
Action: match `skills/verify/`, `.claude/skills/verify/`, `.claude/commands/verify.md`, `.claude/commands/verify/` exactly; fix the guide and `tracks.md` wording with it. Owner's call if the wide match is wanted.

**R1-7. A file another session creates in the checkout during the run goes to an ignored folder, and only the run log says so.** `stop_auto_verify.py:796-798`; guide Edge Case 4; `tracks.md` "Files the run leaves". Confidence 75 (the behaviour is certain and is the guide's choice; the severity is a judgement).
A minimal-track task has the main checkout as its checkout. A run there lasts up to 2 time limits (R1-8), and every new untracked file in the main checkout in that window (a new `tasks/TASK_GUIDE_*.md` before its commit, a `tasks/SESSION_REPORT_*.md`, another ticket's patch file) is moved out. The session that wrote it then gets `pathspec did not match` from `git add`, and `git status` shows nothing, because `.claude/verify-runs/` is ignored. Nothing is deleted. No probe: this is the designed behaviour of `test_ac3_files_the_run_created_are_moved_out_not_deleted`.
Action (pick one, the owner's call): print the count and the `.created` path in the run's last log line and in the `Not done:` slot text; or move only what the run's own process tree could have written (4-C, a throwaway worktree, is on the cut list).

**R1-14. The hook's test run hands `CLAUDE_AUTO_VERIFY_RUN=1` to the tests, and 2 tests of this repo fail under it: a healthy branch gets a false `☑ fail`, which is never retried.** `stop_auto_verify.py:555` (the environment keeps everything but `CLAUDE_PROJECT_DIR` and `CLAUDE_AUTO_VERIFY_BOARD`; `start()` set the flag at `:247`). Confidence 100.
Probe: `env -u CLAUDE_PROJECT_DIR CLAUDE_AUTO_VERIFY_RUN=1 python3 -B -m pytest -q -p no:cacheprovider tests` printed `2 failed, 2912 passed, 1 skipped`: `tests/test_plugin_names.py::test_stop_auto_verify_start_from_a_plugin_finds_the_project` and `::test_a_setup_install_run_from_an_empty_folder_keeps_its_own_project` (`'T900: inside an auto verify run (CLAUDE_AUTO_VERIFY_RUN=1) — nothing started'`). Both pass without the flag (`2 passed`), and with only `CLAUDE_PROJECT_DIR` unset. A test-only branch that changes `tests/test_plugin_names.py`, or any `conftest.py`, helper or fixture under `tests/` (the whole dir runs), and is answered SKIP, ends `☑ fail` and starts a fix round with nothing to fix. It fails closed.
Action: remove `CLAUDE_AUTO_VERIFY_RUN` from the environment of `run_tests` (the tests are not a headless session), and add a test that the test process does not see it.

### P3 — Optional

**R1-8.** `run_tests` starts a new `timeout_s()` clock (`:556`) after `call_claude` used its own (`:536`), plus 60 s for the probe: a run can last twice the limit. AC 1, the docstring (`:551-552`) and `tracks.md` say "inside the run's time limit". Say "its own time limit" or share one deadline. Also the test output reaches the log only when a command ends (`:588`).
**R1-9.** `move_out` removes a folder that was there, empty, before the run (`:637-643`; probe `test_pd_an_empty_folder_that_was_there_before_the_run_stays`: `scratch/` is gone). The docstring says "folders the move emptied"; `tracks.md` does not name the folder removal at all.
**R1-10.** Dead code: `found = vr.docs_only_change(checkout, head) if not tests else None` (`:786`) is never read (`settle_skip` computes it again). `COMMANDS` (`:120`) is defined but the three checks above it spell the tuple out again.
**R1-11.** Stale wording: `verify_record.py:78` ("a SKIP on it is `blocked`"), `stop_auto_verify.py:507` ("so a SKIP on it is `blocked` too"), `test_t403_test_only_verify.py:8` ("a SKIP on it is `blocked`, never a pass").
**R1-12.** Decision 7 cites the guide's "Pins this ticket moves" as its RULE for 4 pins; that list names 2 (`test_t403`, `test_t306`). The other 2 follow from item 1 and from the `ls-files` choice, and the guide's AC 3 still names `git --no-optional-locks status --porcelain -z --untracked-files=all`, which the code does not use. Add both pins and the `ls-files` wording to the guide.
**R1-13.** Design note for the owner, no action asked: a branch that changes a `conftest.py`, a helper or a fixture runs the whole `tests/` or `.claude/hooks/tests/` dir. In this repo `.claude/hooks/tests` has a known failure that reads the live board (`test_find_kanban_section_on_real_current_board`), so such a branch gets `☑ fail` from the hook, and a `fail` is never retried.

### Needs validation

| File | Line | Lead | Missing fact | Safe check |
|---|---|---|---|---|
| `stop_auto_verify.py` | 770, 621-626 | `<log>.created` or `.claude/verify-runs` being a symlink would send moved files outside the main checkout; the guide's Approach 2 asks that each path "stay inside … the destination", and only the source side is checked | whether anything but the user can create that link (the folder is ignored and in the main checkout) | a fixture with `<log>.created` as a link to a temp folder |

### Security review (by hand; Risk High)

- Command run: no shell, fixed argv shapes, paths validated before they reach a command; no injection found. The interpreter is `sys.executable`; `bash` is not pinned (R1-4).
- Trust boundary: the hook now runs the branch's test code itself, with the user's rights and the hook's environment (all variables but `CLAUDE_PROJECT_DIR` and `CLAUDE_AUTO_VERIFY_BOARD`), outside the model's permission layer. Test code can write anywhere the user can, the run-record folder included. That is not new: the Supervisor's own `pytest` calls and the headless `/verify` already run the same code with the same rights. No new secret is exposed and nothing is sent anywhere.
- Record integrity: see "What holds". The one way to a wrong pass found is R1-1 (the content tested is not the content named).
- File move: no delete, no path with `..` or an absolute path, no move through a symlinked folder, tracked and ignored files untouched. Open: R1-3 (move switched off), R1-6 (too wide a match), the destination lead above.
- Git: the new calls are `rev-parse`, `ls-files --others`, `merge-base`; none writes.

### Evidence (commands run by the reviewer, 2026-12-14)

| Check | Result | Output |
|---|---|---|
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `37 passed in 15.86s` (the same with `CLAUDE_AUTO_VERIFY_RUN=1` set: `37 passed in 15.85s`) |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `fef0857e` | pass | `2914 passed, 1 skipped, 6 subtests passed in 183.67s (0:03:03)` |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` at `fef0857e` | pass but the known one | `1 failed, 7100 passed, 7 skipped, 844 subtests passed in 576.81s (0:09:36)` — the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception `` |
| `tests` again under the test run's environment (`CLAUDE_AUTO_VERIFY_RUN=1`, no `CLAUDE_PROJECT_DIR`) | 2 failed (R1-14) | `2 failed, 2912 passed, 1 skipped, 6 subtests passed in 183.66s (0:03:03)` |
| Reviewer probes (4 files, 22 tests) | 8 failed, 14 passed | failed: `test_pc_an_uncommitted_fix…`, `test_q1_gate_verdict…` (R1-1), `test_pc_a_file_the_model_call_left…` (R1-1), `test_pc_bash…` (R1-4), `test_pd_a_non_utf8_file_name…` (R1-3), `test_pd_a_wip_skill…` (R1-6), `test_pd_an_empty_folder…` (R1-9), `test_r1_test_output_that_is_not_utf8…` (R1-2); of the 14, `test_q2…` failed in the first of its 4 runs (not claimed) |
| Mutation controls (15, on a `git archive` copy) | 10 killed, 5 survive | R1-5 |
| Worktree after the review | unchanged but this file | `git status --short`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: before the review it already had one uncommitted line, the hook's `Paused: auto-mode check failed — …` under `## Auto decisions`. The review commit holds only this `## Review round 1` section; that line is left uncommitted, as found.
