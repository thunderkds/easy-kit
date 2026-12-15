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
13. R1-13 and R1-14 kept: the hook's test run keeps `CLAUDE_AUTO_VERIFY_RUN=1`, because nothing inside an auto verify run may start another one (a test that runs `stop_auto_verify.py --start` would otherwise start a real paid run), and it runs the same commands the headless run is asked to run, so it gets the verdict that run would get (the 2 `test_plugin_names.py` tests and the live-board test fail under it in both); relabelled from FACT (review R2-7) — owner decision (past the Debate cap): RULE: tasks/TASK_GUIDE_T423.md:138 "Keep it (Recommended)"
14. Review round 2 R2-1 (P1) fixed by option (b): `blocked` on any untracked file that is not docs-only, on an ignored code or pytest config file outside `__pycache__`, and (R2-5) on a hidden index flag; option (a), the test run on a `git archive` export, is not taken because the repo's tests run git on the repo root, which an export does not have — FACT: .claude/hooks/tests/merge_gate_guard.py:215 "return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)"
15. R2-2, R2-3 (tests for M8, M9, M12 by the wider rule, and the skip-all `conftest.py` the call leaves) and R2-4 fixed; R2-4 needs plumbing because `git --no-optional-locks diff` still rewrote a stale index in a scratch repo (index `66857d6b…` → `e508550b…`; `git diff-index`, `git hash-object`, `git ls-files` left it unchanged) — RULE: `docs/claude-md/tracks.md` `### Admin tag` ("A `fail` starts a **fix round** (T368)")
16. R2-6 kept: a `pytest.ini` above the checkout or `PYTEST_ADDOPTS` in the user's environment reaches the hook's test run as it reaches the headless run, which gets the same environment — FACT: .claude/hooks/stop_auto_verify.py:530 "env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", BOARD_ENV)}"
17. Review round 3 stopped at a gate refusal with no verdict; its three unprobed leads are closed by the stricter rule, not argued: any untracked file, any ignored file outside `__pycache__` folders and `.claude/hooks/.state/`, and a file mode change block the test run; this replaces decision 14's docs-only and code-suffix exceptions, because a test can read a doc or a data file; a test-only run in a checkout with other untracked files is `blocked`, which is no weaker than before T423 — RULE: tasks/TASK_GUIDE_T423.md:33 "No check may be removed or weakened"
18. Review round 3 R3-1 (P1) and R3-2: the headless run's trace `memory/event-trace/_untagged.jsonl` and the run's own `.claude/verify-runs/<ID>-<sha12>.log` are trusted only as direct-child files of that suffix; never a whole folder; a fresh detached worktree is not taken — DEBATED: trust only the direct-child `.jsonl` and `.log` files (Advocate 1: trust `memory/event-trace/` and `.claude/verify-runs/`, optionally only those file shapes; Advocate 2: run the tests in a fresh detached worktree of the commit; Advocate 3: trust only a direct-child `memory/event-trace/*.jsonl` and `.claude/verify-runs/*.log`); settled by written rules: the worktree is a writing git command — FACT: tasks/TASK_GUIDE_T423.md:63 "The hook issues no writing git command"; a whole folder trusts files moved into `.created/` — RULE: tasks/TASK_GUIDE_T423.md:33 "No check may be removed or weakened" ⚠ decided for you — please review
19. R3-3 (tests for a staged change and for the index test's row), R3-4 (`PYTHONPYCACHEPREFIX` set to a new empty folder for the hook's test run) and R3-8 (the dead `TEST_CONFIG` removed) fixed; R3-9 is the flag on decision 13 — RULE: `docs/claude-md/tracks.md` `### Admin tag` ("A `fail` starts a **fix round** (T368)")
20. R3-5, R3-6 and the empty-folder half of R3-7 closed: `blocked` under `core.fileMode=false`, `core.trustctime=false` or `core.checkStat=minimal` (read-only `git config --get`, the smallest change), and on an untracked folder with no listed file in it (`git ls-files --others --exclude-standard --directory`); the result-file half of R3-7 kept as a written gap, because the hook writes its own row into that file — DEBATED: close the three, keep the result file (Advocate 1: hash every tracked file, list empty folders, keep the result file; Advocate 2: hash every tracked file, list empty folders, a grep guard for the result file; Advocate 3: read the three git settings, keep the folder and the result file); all three close (1) and (2) and keep the result file; closing the folder only adds a refusal — RULE: tasks/TASK_GUIDE_T423.md:33 "No check may be removed or weakened"; the result file stays outside the code by design — FACT: .claude/hooks/lib/verify_record.py:433 "return changed <= {report}" ⚠ decided for you — please review
21. Review round 4 R4-1 (P1) and R4-2: the hook runs pytest with `-p no:cacheprovider` and trusts a `.pytest_cache/` from before; a folder the hook's move emptied is removed only when it did not exist before the headless call, so a stray `skills/verify/` from before still ends `blocked` — owner decision (past the Debate cap): RULE: tasks/TASK_GUIDE_T423.md:140 "Remove new empties (Recommended)"
22. R4-3 (the folder rule walks the tree: a folder the index does not hold blocks unless trusted files explain it), R4-4 (`core.fsmonitor` blocks), R4-5 (a trusted name reached through a link blocks), R4-6 (guide AC 1 and this Checks line) and R4-7 (tests for the git failure and the criss-cross base) fixed; each only adds a refusal or a test — RULE: tasks/TASK_GUIDE_T423.md:33 "No check may be removed or weakened"
23. Review round 5 PASS (Opus, owner's choice after Fable's usage limit) with 5 P3s (R5-1 a nested `tests/.pytest_cache/`, R5-2 every new empty folder removed, R5-3 empty folders under trusted prefixes, R5-4 stale wording, R5-5 stale `Checks:` and ignored `reports/`): none fixed in this branch, because any code change needs a new review; all go to a follow-up ticket — RULE: skills/code-review/SKILL.md:28 "| **P3** | Style, minor improvement, documentation | Optional |"
24. Review round 6 (Opus, `qa-expert`, at `a5026bd8`) FAIL: R6-1 (P1) fixed by the owner's option 1 (`importer_commands`: the folder of each test file that imports a changed `test_*.py` module runs too, read-only `git grep` on the commit, a git failure or an unsafe path `blocked`); R6-2 (`tracks.md` "removes no folder") and R6-3 (the WITNESS trace file) fixed — owner decision: RULE: tasks/TASK_GUIDE_T423.md:141 "the hook also runs the folders of test files that import a changed test module"
25. Review round 7 (Opus, `qa-expert`, at `c33b9c86`) FAIL: R7-1 (P1) fixed — `importer_commands` searches every changed test `.py` module as a whole word (`git grep -w -F`) in `*.py` files under the test dirs, and follows helpers; R7-2 (P2) fixed by the owner's choice, each found `test_*.py` file runs alone (a `conftest.py` runs its folder), so an unrelated failing test in the importer's folder does not run; R7-3 (`.py` only), R7-4 (`--no-color`), R7-5 (`GIT_NO_LAZY_FETCH=1`), R7-6 (`tracks.md` folder removal) fixed. Decision 13 stands: the importer files are extra commands the hook adds; the run keeps `CLAUDE_AUTO_VERIFY_RUN=1` — owner decision: RULE: tasks/TASK_GUIDE_T423.md:142 "Importer files only (Recommended)"
26. Review round 8 (Opus, `qa-expert`, at `a736613b`) FAIL: R8-1 (P1) fixed inside the owner's Q200/Q201 rule ("the hook also runs the folders of test files that import a changed test module" → "Importer files only"): a test file that imports the changed module through another test file, a package `__init__.py`, or a `*_test.py` file imports it too, so it runs — a found test file is searched in turn, an `__init__.py` by its package name, `*_test.py` runs like `test_*.py`; measured on this repo at the fix: 248 test files, none over the 100-module cap, at most 73 commands (`test_merge_gate_evidence.py`); R8-2 (P3) the grep drops the `GIT_*_PATHSPECS` variables; R8-3 (P3) tests pin `cap` and `--no-pager`; R8-4 (P3) stale comment and `Checks:` line fixed — owner decision: RULE: tasks/TASK_GUIDE_T423.md:33 "it must still refuse when review, verify or tests have not passed"
27. Review round 9 (Opus, `qa-expert`, at `dc9cc19a`) FAIL: R9-1 (P1) fixed — a found `__init__.py` runs its package folder (like a `conftest.py`) and is still searched by its package name; the import forms a word search cannot see (pytest plugins from config, run-time import names, imports through files outside the test folders) and R9-2 (a common-word package reaches the cap, fails closed) are a written gap in AC 1 and `tracks.md`; R9-3 Evidence rows updated; measured on this repo at the fix: 248 test files, none over the cap, at most 73 commands — owner decision: RULE: tasks/TASK_GUIDE_T423.md:143 "Fix R9-1, write a gap (Recommended)" (the owner chose it in the Supervisor's window, AskUserQuestion)
28. Review round 10 (Opus, `qa-expert`, at `bc65ed76`) FAIL: R10-1 (P1) fixed — any other found file that defines a top-level `test…` function or `Test…` class (read with `git cat-file` and `ast`; a file that does not parse counts as one) runs alone and is searched in turn, so a `python_files` name such as `*_tests.py` runs; R10-2 (P2) fixed — a tracked symlinked `.py` file under the test dirs (`git ls-tree` mode `120000`) raises `ImporterSearchGap`, and the row is `blocked` with that reason; R10-3 (P3) — an import spelled with Unicode letters that Python folds to the module name — added to the written gap; R10-4 stale lines updated; measured on this repo at the fix: 248 test files, none over the cap, at most 73 commands — owner decision: RULE: tasks/TASK_GUIDE_T423.md:144 "Fix: run it if it has tests (Recommended)" / "R10-2 blocked, R10-3 gap (Recommended)" (the owner chose it in the Supervisor's window, AskUserQuestion)
29. Review round 11 (Opus, `qa-expert`, at `55e1d0fc`) FAIL: R11-1 (P1) fixed — the name check `_defines_tests` is gone; every other found file (a helper) runs alone with pytest, which applies the project's own collection rules (a `TestCase` class of any name, `python_functions`, a test inside an `if`), and for such a run exit 5 (no tests collected) is not a fail; a changed file's own run keeps exit 5 a fail; R11-2 (P2) fixed — any `120000` (symlink) or `160000` (submodule) entry under the test dirs raises `ImporterSearchGap`; R11-3 (P3, a blob re-read per grep) is gone with the `cat-file` read; R11-4 stale lines updated; measured on this repo at the fix: the 4 helper files alone each exit 5, 248 test files, none over the cap, at most 75 commands (`tests/conftest.py`) — owner decision: RULE: tasks/TASK_GUIDE_T423.md:145 "Run every found file (Recommended)" / "Block any link (Recommended)" (the owner chose it in the Supervisor's window, AskUserQuestion)
30. Auto verify FAIL at `eb042583` (session de2c69ed-70ea-4abf-ba6b-27085f600761, log `.claude/verify-runs/T423-eb042583eb62.log`): V-1 — the before-call move of a stray `skills/verify/SKILL.md` or `.claude/commands/verify.md` left its emptied untracked folders, so the test-only run ended `blocked` (task item 4); fixed: `remove_emptied_parents` removes them (deepest first; a link or a folder with anything left stays), and the post-call folder snapshot is taken after that move; `test_r4_2` re-pinned to a user folder from before the call, which is still kept. V-2 — `--start ""`/`--retry ""` now give the usage line and exit 2. The hook wrote no fail row because the `Not done:` slot was not in its unwritten state (a Supervisor edit); the slot is back to the template — owner decision: RULE: tasks/TASK_GUIDE_T423.md:146 "Verify run wins (Recommended)" (the owner chose it in the Supervisor's window, AskUserQuestion)
Checks: tests `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` — 119 passed after the verify-run fix; red runs: 30 failed, 5 passed at `210c059a` (first); 4 failed, 1 passed (R6-1); 12 failed, 3 passed (R7); 6 failed, 3 passed (R8); 1 failed (R9-1); 2 failed, 1 passed (R10); 3 failed, 2 passed (R11); 4 failed (verify run V-1, V-2); full suites: see the Evidence row of the last fix commit; `test_find_kanban_section_on_real_current_board` (live board) fails on `main` too; reviews code-review and security-review in rounds 1-12 (round 5 PASS; rounds 6-11 FAIL, fixed; round 12 PASS at `2c7ee7f3`; auto verify FAIL at `eb042583`, fixed); auto verify after the next PASS
Memory: memory/learnings.md — 2026-12-14 T423: a hook that runs a branch's tests uses its own `sys.executable`; a missing pytest is `blocked`; new git calls in the verify hook stay read-only (`ls-files`)
Not done: merge (yours); auto verify: ☑ pass (session 14dae7eb-48ef-45b2-b4d6-cf7b72665299, commit a270d92499504a135ba45ea2b35d10eb378df207, log .claude/verify-runs/T423-a270d9249950.log)
Reopened: 2026-12-15 — the row went back to In Progress for review rounds 6-12 (owner Q200); the earlier Done at `8d2c6aba` no longer counts
Closed: row moved to Done 2026-12-15 — auto verify pass (session 14dae7eb-48ef-45b2-b4d6-cf7b72665299, commit a270d92499504a135ba45ea2b35d10eb378df207); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t423_verify_run.py` (119 tests after the verify-run fix, written for this task; 85 at round 5; moved pins in `tests/test_t306_admin_retry_blocked.py`, `.claude/hooks/tests/test_t403_test_only_verify.py`, `tests/test_auto_verify.py`, `tests/test_auto_verify_skip_pass.py`): `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` → `119 passed in 97.01s` (2026-12-15, verify-run fix); at round 5: `85 passed in 45.82s` (`55879336`) |
| Verification command run | ☑ pass | `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` — `119 passed in 97.01s` after the verify-run fix; earlier: `85 passed` at `55879336` (round 5 PASS) |
| Negative cases hold | ☑ pass | red run of the new tests on the base `210c059a`: `30 failed, 5 passed` (commit `85a839a3`); each fix round's new tests red on the hook before it: `fef0857e` 9-10 failed, `9de0271d` 8, `37d9cc5d` 5, `e68d5fdb` 3, `d3d7e2b8` 4, `567a6bd6` 6 (round 5 reviewer: `6 failed, 79 passed` on a `git archive` copy) |
| verify | ☑ pass | auto-run by hook, session 14dae7eb-48ef-45b2-b4d6-cf7b72665299, commit a270d92499504a135ba45ea2b35d10eb378df207, log .claude/verify-runs/T423-a270d9249950.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | rounds 1-10 reviewed `210c059a..<tip>`: `stop_auto_verify.py`, `lib/verify_record.py`, `lib/auto_closeout.py`, `docs/claude-md/tracks.md`, the moved pins and their callers (`post_tool_trace.py`, the merge gate's `record_confirms_pass` use); the rest of the repo was not re-read |
| Full smoke suite still green (no regression) | ☑ pass | after the verify-run fix (V-1, V-2): `tests` `2914 passed, 1 skipped, 6 subtests passed in 191.81s`; `.claude/hooks/tests` `1 failed, 7182 passed, 7 skipped, 844 subtests passed in 707.90s` — the 1 failure is `test_find_kanban_section_on_real_current_board` (live board, AC 7's exception; fails on `main` too). Earlier runs' `[Errno 17]` failure in `tests/test_auto_verify.py` is a flake on the base too (review round 12: a detached verify run of the previous test re-writes its `__pycache__`) |
| **Companion score (easy-verifier)** | ☑ N/A | the optional `score` skill was not run for this task (easy-verifier is an optional tool) |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: a hook, its library and docs only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` on the base hook
(`210c059a`) → `30 failed, 5 passed`, recorded in commit `85a839a3` at 2026-12-14 19:12:39 +0700, before the
first implementation commit `508b4a84` (19:16:34). The full terminal capture was not saved; this result line
is the record.

**AFTER**: same command after the verify-run fix, 2026-12-15 → `119 passed in 97.01s`; earlier at `55879336`, 2026-12-15T10:31:25+07:00 → `85 passed in 45.82s`.

**DELTA**: a test-only branch whose verify answers SKIP now gets a real verdict from the hook running its tests (`☑ pass … tests run by hook` or `☑ fail`), refused as `blocked` whenever the checkout is not the commit; and one `--retry <ID>` command replaces the hand steps after a `blocked`.

**WITNESS**: the Supervisor ran BEFORE and AFTER: the BEFORE red run is in the main checkout's `memory/event-trace/_untagged.jsonl` (line 13614, 2026-12-14T12:12:34Z, before the `508b4a84` commit at line 13630; review R6-3), the later runs in `memory/event-trace/T423.jsonl`; six fresh reviewers re-ran the tests independently (rounds 1-4 Fable, rounds 5-6 Opus; round 6 re-ran BEFORE on the base hook: `30 failed, 5 passed`).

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

---

## Review round 2

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..9de0271d` on `feat/t423-verify-run` in `../wt-T423`; the fix round is `fef0857e..9de0271d`
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R2-1), 0 P0.** 3 P2, 3 P3.

Skills: `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` were both called in this spawn. The `security-review` skill loaded the diff of the main checkout (branch `main`), not this branch, so I did its three phases by hand on `210c059a..9de0271d`; I started no sub-task for it. `code-review` Phase 4 (apply safe fixes) was not done: the spawn's rule is "change no code".

Lane check: `python3 scripts/lane_check.py tasks/TASK_GUIDE_T423.md 210c059a...9de0271d` printed `lane: C2, 10 files, 1157 lines, EXCEEDS (lines 1157 > 500); unpredicted: …` (warn-only, as in round 1).

Probes: `test_r2_probes.py` (11 tests) and `test_r2_t203.py` in the reviewer's scratch folder, run with the fixtures of `test_t423_verify_run.py` against the worktree (`T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider <file>`), with controls on `git archive` copies of `fef0857e` and `210c059a`. A probe asserts what the hard rule or the guide wants, so a FAILED probe is a finding. Result at `9de0271d`: 9 failed, 2 passed (the 2 are controls). Nothing in the worktree was changed.

### Round 1 findings: status

| Finding | Status at `9de0271d` | Check |
|---|---|---|
| R1-1 (P1) | **Fixed only for the named patterns; the defect is still there (R2-1, R2-2)** | `test_r1_1_an_uncommitted_fix…` and the 4 `…untracked_test_config…` cases are red on `fef0857e`; mutants M1, M2, M3, M10, M11 killed |
| R1-2 | fixed (`errors="replace"`) | red on `fef0857e`; M7 killed. The "wrap the test run so any exception is `blocked`" half was not done; no input found that raises |
| R1-3 | fixed (`_git_paths` reads bytes; `move_created` prints when the list fails) | red on `fef0857e`; M14 killed |
| R1-4 | fixed (`shutil.which("bash", path=<absolute PATH folders>)`, none: `blocked`) | red on `fef0857e`; M5 killed |
| R1-5 | fixed for M4, M7, M9, M14 and the own-worktree retry; M13 (no single merge-base) still has no test; no minimal-track `--retry` test in the task's file | the new tests pass; see R2-3 |
| R1-6, R1-7 | kept, decisions 11 and 12, each with the guide line as its written rule; `tracks.md` now says a `skills/verify-x/` is moved too | read |
| R1-8, R1-9, R1-10, R1-11, R1-12 | fixed (doc says "a time limit of its own"; no `os.rmdir` left; dead code gone; wording; guide lists 4 pins and `ls-files`) | read; `grep -n rmdir .claude/hooks/stop_auto_verify.py`: no hit |
| R1-13, R1-14 | kept, decision 13 (`FACT`, `stop_auto_verify.py:85`, the quote matches the line). The cited line is about the headless session's Stop hooks, not about the tests, so this is a choice, and it is not flagged for the owner. The false `☑ fail` of R1-14 stays possible; it fails closed | read |
| Destination-link lead | fixed (`_no_link_below`) | red on `fef0857e` |

Red run of the new test file on the `fef0857e` hook (a `git archive fef0857e` copy with the new `test_t423_verify_run.py`): `9 failed, 41 passed in 43.53s`. The author's count was 10 failed, 41 passed; the file has 50 tests. The 9: `test_r1_1_an_uncommitted_fix…`, the 4 `test_r1_1_an_untracked_test_config…` cases, `test_r1_2…`, `test_r1_3…`, `test_r1_4…`, `test_r1_lead…`.

Hard rule ("No check may be removed or weakened"): the fix round removes no refusal. It adds two (`blocked` for a checkout that is not the commit, `blocked` for no `bash`), and no assertion of an old pin is loosened (`test_t403` changes one docstring line). The rule is still broken by what T423 as a whole adds: R2-1.

### P0 — Must fix

None.

### P1 — Should fix before merge

**R2-1. A `tests-pass` is still written, and the gate would allow the merge, for a commit whose own test fails: an untracked file outside the three patterns of `tree_differs` decides the test run.** `.claude/hooks/stop_auto_verify.py:647-649` (`risky`), `:857-862`. Confidence 100.
`tree_differs` counts an untracked file from before the run only when it is under `tests/` or `.claude/hooks/tests/`, has one of 7 config names, or is a top-level `.py`/`.pth`. Any other untracked file the tests load is not seen: a module in `src/`, `scripts/`, `lib/`, `.claude/hooks/`, a shell helper, a data file. Ignored files are never seen at all (`ls-files --exclude-standard`).
Scenario (the likely one, not an attack): the Supervisor writes a new module and its test, commits the test and forgets `git add` for the module. That mistake is what makes the branch test-only by git, so a SKIP answer goes to the hook's test run; the tests pass on the working tree; the row says `☑ pass … tests run by hook`, the record says `tests-pass` for a commit where the test cannot even import its module; the close-out and `[admin]` can merge it. Before T423 this input ended `☐ blocked`. This is round 1's R1-1 ("commits the test and forgets `git add` for the helper it imports"), for a helper outside `tests/`.
Probes (`test_r2_probes.py`, all FAILED as findings):

```python
project, checkout, env, _ = t._task(tmp_path, {"tests/test_uses.py": USES})   # imports src/newmod.py
(checkout / "src" / "newmod.py").write_text("def ok():\n    return True\n")   # never `git add`ed
tav._stop(project, env); result, notes = tav._wait_row(checkout)
```

Printed: `row: ☑ pass | committed exit 2 | … tests run by hook (python3 -B -m pytest tests/test_uses.py) — pass` ("committed exit" is the same pytest command on a `git archive HEAD` export). The same with a shell suite that sources an untracked `lib/helper.sh`: `row: ☑ pass | committed exit 127 | … tests run by hook (bash tests/test_x.sh) — pass`. The same with an ignored, sourceless `tests/helper.pyc` (`*.pyc` is in `.gitignore`): `row: ☑ pass`. Control: the same module staged with `git add` but not committed is `☐ blocked` (passed).
Action: a list of risky names cannot close this; the test run must see the commit and nothing else. Two ways, the author's or the owner's choice: (a) run the commands on a clean export of the commit (`git archive <head>` into a temp folder is read-only for git; a suite that needs `.git` then fails, which is `fail`, never a wrong pass) — this also closes R2-2 and R2-5; or (b) write `blocked` when any untracked, not ignored file from before the run is not docs-only by `vr.docs_only_path` (the function exists), and say in `tracks.md` that ignored files are trusted. Add the three probes as red tests. If the owner accepts the working-tree run with a list of names, that is an owner decision to record, with `⚠ decided for you`.

### P2 — Recommended

**R2-2. A file the call left that the hook could not move still decides the test run: `tree_differs` reads the list from before the call, not the tree the tests will run in.** `stop_auto_verify.py:852` (`move_created`), `:857-858` (`kept` is `before`), `:682-698` (the three `not moved` paths), `:717-718` (the list after the call cannot be read: "nothing moved", and the run goes on). Confidence 100.
The first move can leave a file in place: a link at the destination (the case `test_r1_lead_a_link_at_the_destination_moves_nothing` builds), a move error, or a `git ls-files` that fails or passes `GIT_TIMEOUT_S` (5 s) after the call. `tree_differs` then gets `before`, which does not hold that file, and the tests run with it.
Probe (`test_c_a_file_the_call_left_that_could_not_be_moved`, FAILED): the committed test is `assert False`; the stub `claude` writes a root `conftest.py` that marks every test `skip`; `<log>.created` is a link. Printed: `row: ☑ pass | … tests run by hook (python3 -B -m pytest tests/test_bad.py) — pass | conftest still there: True`. It needs a planted link or a git failure, so P2, not P1.
Action: list the untracked files again after the first move; `blocked` when the list cannot be read or when it holds anything that is not in `before`.

**R2-3. Tests do not pin four things the fix round claims.** `.claude/hooks/tests/test_t423_verify_run.py`. Confidence 100. Controls on a `git archive 9de0271d` copy, one edit each, `pytest -x` on the task's file (14 mutants: 10 killed, 4 survive):

| Mutant | Result | What is not pinned |
|---|---|---|
| M8: drop `changed.discard(report_rel)` (`:646`) | `50 passed` | the result file is excepted. No test runs a test-only SKIP with the report uncommitted and changed, which is the state of every `--retry` (the blocked row is in the report) |
| M9: drop the move after the test run (`:867`) | `50 passed` | Edge Case 1: a file the test run itself creates is moved |
| M12: drop the `path.startswith(vr.TEST_DIRS)` clause (`:647`) | `50 passed` | an untracked helper under `tests/` that is not named like a config (the 4 cases are all caught by the name or the top-level clause) |
| M13: `top is None` no longer gives `blocked` (`:857`) | `50 passed` | "untracked files not read (git)" blocks the test run |

Also: `test_r1_1_a_file_the_call_left_never_reaches_the_test_run` passes on `fef0857e` (it is not in the 9 red tests): its `conftest.py` holds `made by the run`, a `NameError`, so the run fails with or without the early move. Mutant M4 (no move before the tests) is killed only by `test_r1_3…`, by accident. Round 1's M13 (no single merge-base) still has no test.
Action: add the four tests; give that `conftest.py` the skip-all body of round 1's second probe so the test is red on `fef0857e`.

**R2-4. The new `git diff <head>` rewrites the index of the task's checkout; AC 3 says "The hook issues no writing git command".** `stop_auto_verify.py:643`, `:619` (`_git_paths` has no `--no-optional-locks`). Confidence 100.
`git diff` against the working tree refreshes the index and writes it back when a file's stat data is stale (it takes `index.lock` to do so). A live session that runs `git add` or `git commit` in that checkout at that moment gets `Unable to create '…/index.lock': File exists`. `test_t189_ac6` checks subcommand names only, and `diff` was already in its set (for commit-to-commit diffs), so it does not see this.
Probe (`test_j_the_tree_check_writes_no_index`, FAILED): a tracked test file is touched (`os.utime`, same content), then a test-only SKIP run: `row: ☑ pass | index changed: True` (sha1 of `.git/…/index` before and after). Control on the `fef0857e` copy: `index changed: False` (passed).
Action: `git --no-optional-locks -C <top> diff …` in `_git_paths` (one token), and the probe as a test.

### P3 — Optional

**R2-5.** An index flag hides an uncommitted edit from `git diff`: after `git update-index --assume-unchanged tests/test_bad.py` (or `--skip-worktree`) and a passing edit of that file, the row is `☑ pass` for a commit whose test is `assert False` (`test_d…`, 2 cases, FAILED). It takes a deliberate git command, so P3; option (a) of R2-1 closes it.
**R2-6.** Pytest settings from outside the checkout decide the hook's test run: a `pytest.ini` in the parent folder of the worktree with `addopts = --collect-only`, or `PYTEST_ADDOPTS=--collect-only` in the hook's environment, gives `☑ pass` for `assert False` (`test_e…`, `test_f…`, FAILED). Both are the user's own environment, and a model PASS has the same weakness. Note that this machine does set `PYTEST_ADDOPTS` (see item 4 below), so the variable does reach the hook's run. Action if wanted: drop `PYTEST_ADDOPTS` from the test run's environment and pass `--rootdir <checkout> -c /dev/null`-style options, or use the export of R2-1 (a).
**R2-7.** Decision 13 is labelled `FACT`, but the cited line does not decide the question (it is about the headless session's Stop hooks). The report template says an undecided choice is `DEBATED` or `SAFER OPTION` with `⚠ decided for you`. Relabel it, so the owner sees R1-14 (a false `☑ fail` on a healthy branch that changes `tests/test_plugin_names.py` or a shared helper).

### Item 4: `test_t203_ac3_off_still_runs_a_marked_task[start]` — not caused by T423

Cause, with probes (`test_r2_t203.py`):
1. This machine's shell sets `PYTEST_ADDOPTS=-o tmp_path_retention_policy=failed` (`env | grep -i pytest`). With that policy pytest deletes a passed test's `tmp_path`, and the next test with the same 30-character folder name gets the same folder. Probe: a test with the kit test's name printed the same path for both cases, `…/pytest-142/test_t203_ac3_off_still_runs_a0` for `[stop]` and for `[start]`.
2. `[stop]` returns when the row says `☑ pass`, but its detached run is still in the close-out. That process then imports a module from the fixture's `proj/.claude/hooks/lib/` for the first time, and Python's bytecode write creates the missing parent folders again.
3. `[start]` then calls `(project / ".claude").mkdir(parents=True)` (`tests/test_auto_verify.py:123`) in the same folder: `FileExistsError`.
Probe of step 2 on the base, without any T423 code (`git archive 210c059a` copy): delete the fixture folder right after the row is seen, make it again, watch for `proj/.claude`. Printed: `proj/.claude came back in 1 of 30 runs: [(0, True, ['proj', 'proj/.claude', 'proj/.claude/hooks', 'proj/.claude/hooks/lib', 'proj/.claude/hooks/lib/__pycache__', 'proj/.claude/hooks/lib/__pycache__/task_context.cpython-314.pyc'])]`. At `9de0271d`: 0 of 30. The work between the row write and the close-out is the same in `210c059a` and `9de0271d` (`write_slot`, then `ac.close_out`; only the slot's words for `tests-pass` differ), and no test in `tests/` reaches the hook's test run (`grep -n "tests run by hook\|tests-pass" tests/*.py`: no hit), so no nested pytest run of T423 is involved. My full `tests` run at `9de0271d` passed (below), and 8 runs of `-k t203` passed.
It is a race of the old fixture with that retention policy; it can hit any two tests of that file that share a truncated name. Not a T423 finding. A separate small ticket could set `PYTHONDONTWRITEBYTECODE=1` in `tav._env`, or make the test wait for the run's end (`_run_finished`).

### Security review (by hand on `210c059a..9de0271d`; Risk High)

- Command run: unchanged shape (argv lists, no shell, paths that passed `SAFE_PATH`). `bash` is now resolved only in absolute PATH folders; `python3` is `sys.executable`. No injection found. The child still gets the full PATH, so a suite that itself calls a tool by name resolves it as any test run does.
- Integrity of the pass (the one real risk of this task): the record reader is sound (round 1); the content tested is still not proven to be the content named: R2-1 (P1), R2-2, R2-5, R2-6.
- File move: no delete, no folder removed, no move through a link on either side (`_no_link_below` walks from `.claude/verify-runs` down; the folder itself is checked). Names that are not UTF-8 are kept as bytes and shown escaped.
- Git: new calls are `ls-files --others` and `diff --name-only <head>`; the second can write the index (R2-4). No other write.
- No secret, network call or new privilege in the diff. No HIGH or MEDIUM vulnerability in the skill's sense (code execution, injection, data exposure) found.

### Evidence (commands run by the reviewer, 2026-12-14)

| Check | Result | Output |
|---|---|---|
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `50 passed in 21.86s` (4 runs, all 50 passed) |
| The new test file on the `fef0857e` hook | red | `9 failed, 41 passed in 43.53s` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `9de0271d` | pass | `2914 passed, 1 skipped, 6 subtests passed in 185.46s (0:03:05)` (the t203 test passed) |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` at `9de0271d` | pass but the known one | `1 failed, 7113 passed, 7 skipped, 844 subtests passed in 579.61s (0:09:39)` — the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception |
| `tests/test_auto_verify.py` beside 4 looped runs of the task's file (shared pytest temp root) | pass | `253 passed in 98.62s (0:01:38)` |
| Reviewer probes `test_r2_probes.py` (11) | 9 failed, 2 passed | failed: `test_a…`, `test_b…`, `test_i…` (R2-1), `test_c…` (R2-2), `test_j…` (R2-4), `test_d…` ×2 (R2-5), `test_e…`, `test_f…` (R2-6); passed: the 2 controls (staged helper `blocked`; deleted tracked test not a pass) |
| Mutation controls (14, on a `git archive 9de0271d` copy) | 10 killed, 4 survive | R2-3 |
| Worktree after the review | unchanged but this file | `git status --short`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` under `## Auto decisions` is left uncommitted and in place, as found. The review commit holds only this `## Review round 2` section.

---

## Review round 3

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..e68d5fdb` on `feat/t423-verify-run` in `../wt-T423`; fix rounds 2 and 3 are `9de0271d..e68d5fdb` (`37d9cc5d`, `c84b869f`, `e68d5fdb`)
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R3-1), 0 P0.** 2 P2, 6 P3.

Skills: `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` were both called in this spawn. `security-review` again loaded the diff of the main checkout (branch `main`), so I did its three phases by hand on `210c059a..e68d5fdb` and started no sub-task for it. `code-review` Phase 4 (apply safe fixes) was not done: the spawn's rule is "change no code".

Lane check: `python3 scripts/lane_check.py tasks/TASK_GUIDE_T423.md 210c059a...e68d5fdb` printed `lane: C2, 10 files, 1366 lines, EXCEEDS (lines 1366 > 500); unpredicted: …` (warn-only, as in rounds 1 and 2).

Probes: `test_r3_probes.py` (14 tests) in the reviewer's scratch folder (`/tmp/claude-1000/s/257802561314/scratchpad/r3/`), run with the fixtures of `test_t423_verify_run.py` against the worktree (`T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider <file>`). A probe asserts what the hard rule, the guide or the owner's item 1 wants, so a FAILED probe is a finding. Result at `e68d5fdb`: 8 failed, 6 passed (5 controls and the real-worktree check). Nothing in the worktree was changed.

### Round 2 findings and the round 3 leads: status

| Finding | Status at `e68d5fdb` | Check |
|---|---|---|
| R2-1 (P1) | **fixed** by the strict rule: any untracked file, and any ignored file outside `__pycache__` folders and `.claude/hooks/.state/`, is `blocked` (`stop_auto_verify.py:695-703`) | round 2 probes `test_a`, `test_b`, `test_i` now pass; `test_r2_1_any_untracked_file_is_blocked` ×3 and `test_r2_1_an_ignored_code_file_is_blocked` are red on the `9de0271d` hook |
| R2-2 | fixed: the untracked list is read again after the first move; a new entry or an unread list is `blocked` (`:906-911`) | round 2 probe `test_c` passes; `test_r2_2_…could_not_be_moved_blocks` red on `9de0271d` |
| R2-3 | M8 and M9 have tests (`test_r2_3_…`), M12 is gone with the wider rule; the skip-all `conftest.py` body is in. Still no test: M13 (`now is None` gives `blocked`) and round 1's M13 (no single merge-base). See R3-3 | read; the two `test_r2_3_…` tests pass |
| R2-4 | fixed: `git diff-index` and `git hash-object` (no `-w`) replace `git diff` (`:637-662`) | round 2 probe `test_j` passes (index bytes unchanged); `test_r2_4_…` red on `9de0271d` |
| R2-5 | fixed: `git ls-files -v -z`, a lower-case tag or `S` is `blocked` (`:684-693`) | round 2 probe `test_d` ×2 passes; `test_r2_5_…` ×2 red on `9de0271d` |
| R2-6 | kept, decision 16, `FACT` with a line that matches (`stop_auto_verify.py:530`). Round 2 probes `test_e`, `test_f` still fail, as recorded | read |
| R2-7 | relabelled `RULE` (decision 13), citing the hook's docstring line 85. The round 2 action was "so the owner sees R1-14": the decision still carries no `⚠ decided for you`. See R3-9 | read |
| Lead 1 (file mode) | fixed with the default `core.fileMode`: the two modes of `git diff-index --raw` are compared (`:656`) | `test_r3_a_mode_only_change_is_blocked` red on the `37d9cc5d` hook. Not with `core.fileMode=false`: R3-5 |
| Lead 2 (an untracked doc) | fixed (`untracked_code = sorted(kept)`, `:695`) | `test_r3_an_untracked_doc_a_test_reads_is_blocked` red on `37d9cc5d` |
| Lead 3 (an ignored data file) | fixed (`:696-697`) | `test_r3_an_ignored_data_file_is_blocked` red on `37d9cc5d` |

Red runs, each on a `git archive e68d5fdb` copy with only `stop_auto_verify.py` replaced by the older one: on the `9de0271d` hook `11 failed, 54 passed` (the author's 8 of that time, plus round 3's tests that hook also fails); on the `37d9cc5d` hook `5 failed, 60 passed` (`test_r2_1_an_ignored_code_file…`, `test_r3_an_untracked_doc…`, `test_r3_an_ignored_data_file…`, `test_r3_a_mode_only_change…`, `test_r1_4_a_bash_the_checkout_ships…`), as the author reported.

### What holds (checked)

- `_changed_since`: an intent-to-add file (`git add -N`), a tracked test replaced by a link, a deleted tracked file, and a file staged and then put back in the tree are all `☐ blocked` (probes `test_c`, `test_e`, `test_g`, `test_h`: passed). The check compares with the `head` the run was started for, not with `HEAD`, so a commit made during the run is seen. `git hash-object -- <path>` applies the same clean and end-of-line filters as `git status`, so a file git calls clean is called clean here.
- `__pycache__`: a `.pyc` in `__pycache__` with no `.py` beside its folder is not imported (PEP 3147), the committed test then fails: row `☑ fail` (probe `test_b`: passed). Pytest does not collect inside `__pycache__`.
- No git state is written: the new calls are `diff-index` (twice), `hash-object` without `-w`, `rev-parse --verify`, `ls-files -v`, `ls-files --others [--ignored]`. Round 2's index probe passes.
- `--retry`, `move_out`, `run_tests` and the record reader are not changed by fix rounds 2 and 3 (`git diff 9de0271d..e68d5fdb -- .claude/hooks/stop_auto_verify.py`: only `_changed_since`, `tree_differs` and the re-listing in `run()`); `verify_record.py` and `auto_closeout.py` are unchanged since `9de0271d`.
- Hard rule: fix rounds 2 and 3 remove no refusal and loosen no old pin. Every input that ended `blocked` before T423 and now ends `☑ pass` needs a deliberate set-up or an unusual test (R3-4 to R3-7, and decision 16); none is the "forgot `git add`" class of R1-1 and R2-1.
- Usability, the real task worktree: the hook's own `untracked()` and `tree_differs()` on `../wt-T423` at `e68d5fdb` return `set()` and `''` (probe `test_m`: passed; 0 untracked files, ignored files only under `__pycache__`, no index flag). So a run is not blocked by what is in the worktree now. It is blocked by what the run itself adds: R3-1.

### P0 — Must fix

None.

### P1 — Should fix before merge

**R3-1. In a real run the test-only path always ends `☐ blocked`: the headless `/verify` call itself leaves an ignored file in the checkout, and fix round 3 blocks on it.** `.claude/hooks/stop_auto_verify.py:668-669` (`IGNORED_TRUSTED_*`), `:696-697`, `:913`; `.claude/hooks/post_tool_trace.py:44-45`, `:160`. Confidence 90 (the block is certain and probed; that every real run writes the file rests on the two T422 runs below).
`call_claude` runs `claude -p "/verify <ID>"` with cwd = the checkout and without `CLAUDE_PROJECT_DIR` (`:530-532`), so that session's project is the checkout. The kit's PostToolUse hook `post_tool_trace.py` (wired in `.claude/settings.json:50`; it has no `CLAUDE_AUTO_VERIFY_RUN` check) then appends every tool call of that session to `<checkout>/memory/event-trace/_untagged.jsonl` (or `<ID>.jsonl`). `.gitignore` ignores `memory/event-trace/`, so `move_created` does not move it (it reads `ls-files --others --exclude-standard`), and `tree_differs` then finds an ignored file outside `__pycache__` and `.claude/hooks/.state/`: `blocked (ignored files could change the test run: memory/event-trace/_untagged.jsonl)`. The tests never run.
Evidence that the real run writes it: `../wt-T422/memory/event-trace/_untagged.jsonl` has 7 entries stamped `2026-12-14T09:13`-`09:14` UTC, the first a `Skill` `wake` call at `09:13:10`, and 11 stamped `09:29`-`09:30`; the two T422 run logs in the main checkout, `.claude/verify-runs/T422-f8bc3f87879d.log` and `T422-4b44e0183100.log`, were created at `16:13:07 +0700` and `16:29:00 +0700` and last written at `16:14:53` and `16:31:02` (`"num_turns":11` and `14`). 19 of the 28 `../wt-*` worktrees on this machine hold a `memory/event-trace/` file.
Probe (`test_n_the_trace_the_real_headless_run_writes`, FAILED): the stub `claude` writes that one file as the real session does; the committed test passes.

```python
project, checkout, env, _ = t._task(tmp_path, {"tests/test_ok.py": t.GOOD_TEST},
                                    create={"memory/event-trace/_untagged.jsonl": "{}\n"})
tav._stop(project, env); result, notes = tav._wait_row(checkout)
```

Printed: `row: ☐ blocked | … — blocked (ignored files could change the test run: memory/event-trace/_untagged.jsonl)`. The same with the trace there before the run, which is the state of a session that works in the task's own worktree (`test_k…`, FAILED).
Why P1: it fails closed, so the hard rule holds. But the owner's item 1 ("A test-only change gets a real verify verdict (run the tests), not SKIP written as blocked") and AC 1's pass and fail results are then reached only with the stub `claude`, which writes no trace; at `9de0271d` the path worked in a real run, so fix rounds 2 and 3 took the feature away. `--retry` cannot help: the second run blocks on the same file. Usability check 4 of this review ("a normal run here is not always `blocked`") therefore fails for the run, though the worktree is clean now.
Action (the author's or the owner's choice, each with the probe as a red test): (a) add the kit's own runtime folders the headless session writes, `memory/event-trace/` at least, to `IGNORED_TRUSTED_PREFIXES`, by the reason already given for `.claude/hooks/.state/` ("this kit's own runtime state, written by the hooks during the session"), and say so in AC 1 and `tracks.md`; or (b) block only on ignored files that were not there before the call and are not under those folders. A test that reads the live trace is then trusted like one that reads `.state/`; that is an owner decision to record.

### P2 — Recommended

**R3-2. A task whose checkout is the main checkout is always `blocked` on the test-only path, by the run's own log; decision 17 and `tracks.md` give another reason.** `stop_auto_verify.py:696-697`; `docs/claude-md/tracks.md` `### Auto verify (Stop hook)` ("A test-only task run from a checkout that holds other untracked files is so `blocked`"); decision 17. Confidence 100.
`start()` writes the run log to `<main checkout>/.claude/verify-runs/<ID>-<sha12>.log` before the run, and `.gitignore` ignores that folder. For a minimal-track task (its checkout is the main checkout) the log is an ignored file outside the trusted set.
Probe (`test_l_usability_a_clean_main_checkout`, FAILED): main checkout on a task branch, no untracked file, no ignored file (`git ls-files --others --ignored --exclude-standard` prints nothing), passing test: `row: ☐ blocked | … (ignored files could change the test run: .claude/verify-runs/T951-a416889a6bad.log)`.
On the question put to this review: I agree that this is no weaker than before T423 (the same input ended `blocked` at `210c059a`, and no check is removed). I do not agree with the reason as written: the owner's untracked files are not what blocks; a spotless main checkout is blocked too, so item 1 never reaches a minimal-track task. Add `.claude/verify-runs/` to the trusted prefixes (the hook writes it; the tests' `.created/` copies are under it, so name the log files only if that is too wide), or say in decision 17 and `tracks.md` that the test-only run works only in a task's own worktree.

**R3-3. Tests do not pin three checks of the fix rounds.** `.claude/hooks/tests/test_t423_verify_run.py`. Confidence 100.

| Mutant (on a `git archive e68d5fdb` copy) | Result | What is not pinned |
|---|---|---|
| `changed = set(staged)` → `changed = set()` (`:644`) | `65 passed` | a staged change blocks. No test stages anything; the staged paths are also taken out of the content check (`set(looks) - staged`, `:654`), so with this mutant a staged fix of a failing test is not seen at all. Round 2's probe `test_g` and this round's `test_h` cover it and pass on the real hook |
| not run (read): `now is None` → `blocked` (`:907-908`) | no test | round 2's M13 |
| not run (read): no single merge-base → `blocked` (`:919-921`) | no test | round 1's M13 |

Also `test_r2_4_the_run_never_rewrites_the_index` does not assert the row: a touched, unchanged file must still give `☑ pass` (the `hash-object` half of `_changed_since`); it does today (round 2 probe `test_j` prints `☑ pass`).
Action: add a staged-change test and a row assertion; the other two need a failing git, so a unit test of `tree_differs` / `one_base` with a stubbed call is enough.

### P3 — Optional

Each of R3-4 to R3-7 is a `☑ pass … tests run by hook` for a commit whose own test fails on a clean clone, so each touches the hard rule. Each needs a deliberate step or an unusual test, as R2-5 did, so P3. They are listed so that the owner decides, not the reviewer.

**R3-4. `__pycache__` is trusted, and Python loads a `.pyc` whose header names the source's mtime and size without reading the source.** `stop_auto_verify.py:668`, `:697`. Probe `test_a_forged_pyc…` (FAILED): committed `tests/helper.py` returns False; `tests/__pycache__/helper.cpython-314.pyc` is built from other code with the committed file's mtime and size; `git status` is empty; row `☑ pass`. `-B` stops the writing of bytecode, not the reading. Not reachable by accident (an edit of the same size in the same second after a run that wrote bytecode). Action if wanted: give the test run `PYTHONPYCACHEPREFIX=<a new empty folder>` in `run_tests`' environment; Python and pytest's assertion rewriting then ignore every `__pycache__` in the checkout, and the trusted folder holds nothing a test run loads.
**R3-5. `core.fileMode=false` hides the file mode change that lead 1 closed.** `:656`. Probe `test_d…` (FAILED): `git config core.fileMode false`, then `chmod +x tests/tool.sh`: row `☑ pass`; `test_r3_a_mode_only_change_is_blocked` covers the default setting only. With that setting git reports the index mode for the working tree. Action if wanted: compare `os.stat` with the mode at `head` for the paths the tests could run, or `blocked` when `core.fileMode` is false.
**R3-6. An edit that keeps size and mtime is not seen when `core.trustctime=false`.** `:645-647` (`diff-index` lists by stat data). Probe `test_f…` (FAILED): `git status` is empty too, so this is git's own meaning of clean. Recorded, no action asked.
**R3-7. Two things outside git's lists still reach the test run.** (a) An empty untracked folder: git lists none, and `move_out` leaves the folder of a moved file in place (R1-9), so a test that writes into `out/` passes here and fails on a clean clone (probe `test_i…`, FAILED). (b) The result file is excepted (`changed.discard(report_rel)`, `:694`), so a committed test that reads its own task's report passes on an uncommitted edit of it (probe `test_j…`, FAILED). (b) cannot be closed while the hook writes its row into that file. Recorded; say both in `tracks.md` if wanted.
**R3-8.** Dead code: `TEST_CONFIG` (`stop_auto_verify.py:606-608`) has no reader since `c84b869f` (`grep -n TEST_CONFIG`: the definition only). Its comment still names R1-1's pattern rule.
**R3-9.** Decision 13 (R2-7): the label is now `RULE`, the cited line is the hook's own docstring about the headless session's Stop hooks, and there is still no `⚠ decided for you`. The owner still cannot see from the report that a healthy branch that changes `tests/test_plugin_names.py` or a shared helper gets a false `☑ fail` (R1-14). Add the flag.

### Security review (by hand on `210c059a..e68d5fdb`; Risk High)

- Phase 1 and 2 (context, comparison with the existing patterns): the hook keeps its patterns: argv lists, no shell, `GIT_NO_REPLACE_OBJECTS=1` and a 5 s limit on every git call, paths from git read as bytes. The new calls take `head` (a full hash checked by the caller) and paths that git itself printed; `hash-object -- <path>` and `rev-parse --verify <head>:<path>` cannot read a path as an option.
- Phase 3 (the pass is the asset): the record reader is unchanged and sound (round 1). The content tested is now the commit's, with the exceptions R3-4 to R3-7 and decision 16 (the user's own pytest environment). None gives a new way to forge a record, and each needs write access to the checkout or its git config, which already lets the same actor commit a passing test.
- File move: unchanged since round 2 (no delete, no folder removed, no move through a link).
- No secret, network call or new privilege in the diff. No HIGH or MEDIUM vulnerability in the skill's sense (code execution, injection, data exposure) found.

### Evidence (commands run by the reviewer, 2026-12-14)

| Check | Result | Output |
|---|---|---|
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `65 passed in 28.77s` |
| The test file on the `9de0271d` hook / on the `37d9cc5d` hook | red | `11 failed, 54 passed in 31.10s` / `5 failed, 60 passed in 30.27s` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `e68d5fdb` | pass | `2914 passed, 1 skipped, 6 subtests passed in 192.26s (0:03:12)` |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` at `e68d5fdb` | pass but the known one | `1 failed, 7128 passed, 7 skipped, 844 subtests passed in 618.15s (0:10:18)` — the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception |
| Reviewer probes `test_r3_probes.py` (14) | 8 failed, 6 passed | failed: `test_n…`, `test_k…` (R3-1), `test_l…` (R3-2), `test_a…` (R3-4), `test_d…` (R3-5), `test_f…` (R3-6), `test_i…`, `test_j…` (R3-7); passed: controls `test_b`, `test_c`, `test_e`, `test_g`, `test_h`, and `test_m` (the real worktree) |
| Round 2 probes `test_r2_probes.py` (11) on `e68d5fdb` | 2 failed, 9 passed | failed: `test_e…`, `test_f…` (R2-6, kept by decision 16); the 7 others that failed in round 2 now pass |
| Mutation control (1, on a `git archive e68d5fdb` copy) | survives | R3-3 |
| Worktree after the review | unchanged but this file | `git status --short`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` under `## Auto decisions` is left uncommitted and in place, as found. The review commit holds only this `## Review round 3` section.

---

## Review round 4

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..567a6bd6` on `feat/t423-verify-run` in `../wt-T423`; the fix rounds since round 3 are `e68d5fdb..567a6bd6` (`d3d7e2b8`, `567a6bd6`)
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R4-1), 0 P0.** 1 P2, 5 P3.

Skills: `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` were both called in this spawn. `security-review` again loaded the diff of the main checkout (branch `main`), so I did its three phases by hand on `210c059a..567a6bd6` and started no sub-task for it. `code-review` Phase 4 (apply safe fixes) was not done: the spawn's rule is "change no code".

Lane check: `python3 scripts/lane_check.py tasks/TASK_GUIDE_T423.md 210c059a...567a6bd6` printed `lane: C2, 10 files, 1507 lines, EXCEEDS (lines 1507 > 500); unpredicted: …` (warn-only, as in rounds 1 to 3).

Probes: `test_r4_probes.py` (25 tests) in the reviewer's scratch folder (`/tmp/claude-1000/s/257802561314/scratchpad/r4/`), run with the fixtures of `test_t423_verify_run.py` against the worktree (`T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s <file>`). A probe asserts what the hard rule, the guide or the owner's items want, so a FAILED probe is a finding. Result at `567a6bd6`: 7 failed, 18 passed (17 controls and the read-only scan of the real worktrees). Nothing in the worktree was changed.

### Round 3 findings: status

| Finding | Status at `567a6bd6` | Check |
|---|---|---|
| R3-1 (P1) | **fixed**: a direct-child `memory/event-trace/*.jsonl` is trusted (`stop_auto_verify.py:695-703`); decision 18 (`DEBATED`, 3 Advocates, `⚠`), guide Questions Log line 137, AC 1 and `tracks.md:637-639` say so | round 3 probes `test_n`, `test_k` pass; `test_r3_1_the_trace_the_headless_run_writes_does_not_block` is red on the `e68d5fdb` hook. Real use: see "Real use" below |
| R3-2 | fixed: a direct-child `.claude/verify-runs/*.log` is trusted; never `.created/` | round 3 probe `test_l` passes; `test_r3_2_…` red on `e68d5fdb`; `test_r3_1_only_direct_child_runtime_files_are_trusted` ×3 pass; mutant "no direct-child rule" killed |
| R3-3 | staged-change test added (mutant `changed = set()` now killed: `1 failed, 75 passed`); `test_r2_4_…` asserts the row. Still no test for `now is None` → `blocked` (`:953-954`) and for no single merge-base → `blocked` (`:965-967`); decision 19 names only the two that were done. See R4-7 | mutation control; `grep -n "no single merge-base\|untracked files not read" .claude/hooks/tests/test_t423_verify_run.py`: no hit |
| R3-4 | fixed: `PYTHONPYCACHEPREFIX` is a new empty folder for the test run (`:560-566`) | round 3 probe `test_a` passes; `test_r3_4_…` red on `e68d5fdb`; controls `test_i`, `test_i2` (below) |
| R3-5, R3-6 | fixed: `blocked` under `core.fileMode=false`, `core.trustctime=false`, `core.checkStat=minimal` (`_stat_untrusted`, `:670-684`); decision 20 (`DEBATED`, `⚠`), Questions Log line 139 | round 3 probes `test_d`, `test_f` pass; the 3 `test_r3_5_6_…` cases red on the `d3d7e2b8` hook |
| R3-7 (a) empty folder | fixed for a bare empty folder (`:726-727`, `:742`); **the fix brings a new defect, R4-2**, and a folder with a trusted ignored file in it is not seen (R4-3) | round 3 probe `test_i` passes; `test_r3_7_…` red on `d3d7e2b8` |
| R3-7 (b) result file | kept as a written gap, decision 20, `FACT` `.claude/hooks/lib/verify_record.py:433 "return changed <= {report}"` (the quote matches the line), `⚠` | round 3 probe `test_j` still fails, as recorded |
| R3-8 | fixed (`TEST_CONFIG` removed) | `grep -n TEST_CONFIG .claude/hooks/stop_auto_verify.py`: no hit |
| R3-9 | answered by the owner: decision 13 now cites `tasks/TASK_GUIDE_T423.md:138` "Keep it (Recommended)" | read; the line is there |

Red runs, each on a `git archive 567a6bd6` copy with only `stop_auto_verify.py` replaced by the older one: on the `e68d5fdb` hook `7 failed, 69 passed` (the author's 3: `test_r3_1_the_trace…`, `test_r3_2…`, `test_r3_4…`; plus the 4 below, which that hook also fails); on the `d3d7e2b8` hook `4 failed, 72 passed` (the 3 `test_r3_5_6_…` cases and `test_r3_7_…`), as the author reported.

### What holds (checked)

- `_stat_untrusted`: other spellings (`core.fileMode` = `0`, `no`, `off`; `core.trustctime=OFF`; `core.checkStat=MINIMAL`), a worktree-scope value (`extensions.worktreeConfig` + `git config --worktree`), a value from `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_0`/`GIT_CONFIG_VALUE_0`, and a value in an `includeIf` file are all `☐ blocked` (controls `test_g` ×5, `test_g2`, `test_g3`, `test_g4`: passed). `git config --bool --get` does the spelling; a value git cannot read as a bool exits 128, which raises, which is `blocked`. The `git config` call gets the same environment as the `diff-index` call, so both read the same scopes.
- `_trusted_ignored`: `memory/event-trace/conftest.py`, `memory/event-trace/a.jsonl/conftest.py` (a folder named like a trace), `.claude/verify-runs/x.log/conftest.py`, `.claude/verify-runs/sitecustomize.py`, `memory/event-trace/x.pth`, `.claude/verify-runs/a.created/b.log` all block (control `test_h2` ×6: passed). git lists files, so a name with `/` after the folder is never a direct child. Pytest loads a `conftest.py` only from the folders above the test paths, never from these two.
- The folder filter's prefix match: every listed folder ends with `/`, so `a/` does not hide `ab/` (control `test_e2`: `blocked`, names `ab/`).
- `PYTHONPYCACHEPREFIX`: the test process sees the prefix, no `.pyc` reaches the checkout, and the temp folder is gone after the run, after a timed-out run too (controls `test_i`, `test_i2`: passed). Pytest's assertion rewriting uses `sys.pycache_prefix`, so its `*-pytest-*.pyc` files are read and written there only. `-p no:cacheprovider` has no part in this; it matters for R4-1.
- Hard rule (item 3 of this review): no refusal is removed by `e68d5fdb..567a6bd6`; two kinds of ignored file stop blocking (decision 18) and 4 refusals are added. A `tests-pass` for a commit whose own tests fail is still reachable only through: decision 20's result file, decision 16's environment, decision 18's trusted files when a committed test reads them, and the deliberate set-ups R4-3 to R4-5 below. None is the "forgot `git add`" class of R1-1 and R2-1.
- `--retry`, `move_out`, the record reader (`verify_record.py`) and `auto_closeout.py` are unchanged since `e68d5fdb` (`git diff --stat e68d5fdb..567a6bd6`: the hook, its test file, `tracks.md`, the guide and this report only).

### Real use (item 4 of this review)

- A real headless run leaves only trusted files in a fresh worktree. `../wt-T422` (two real `claude -p "/verify T422"` runs on 2026-12-14) holds, outside git's tracked files, `memory/event-trace/_untagged.jsonl` and an empty `.claude/hooks/.state/`; the 52 trace entries of its headless sessions show its scratch files went to `/tmp/…`. The hook's own `untracked()` and `tree_differs()` call `../wt-T422` clean now (scan `test_w`). The main checkout has no `.claude/verify-runs/*.created` folder yet, so there is no real evidence about moved files.
- So the first test-only SKIP run in a fresh worktree reaches the tests. The second one does not (R4-1), and 9 of the 28 `../wt-*` worktrees on this machine would be `blocked` today by an ignored or untracked file: 7 hold a `.pytest_cache/` (`wt-T194`, `wt-T237`, `wt-T351`, `wt-T358`, `wt-t328`, `wt-t389`, `wt-t390`), 3 hold ignored `reports/` files that Stage 4 or a review wrote (`wt-T358`, `wt-t163`, `wt-t313`), `wt-t328` also holds 34 untracked files. 16 are clean; 3 have only an uncommitted tracked change (`wt-T162`, `wt-T388`, `wt-T423`; for the last two it is their own report file).

### P0 — Must fix

None.

### P1 — Should fix before merge

**R4-1. The hook's own test run leaves a `.pytest_cache/` in the checkout, and every later test-only run there ends `☐ blocked` on it; `--retry` too.** `.claude/hooks/lib/verify_record.py:138`, `:143` (the commands are `python3 -B -m pytest <path>`, with no `-p no:cacheprovider`), `.claude/hooks/stop_auto_verify.py:581-591` (run as they are), `:737` (any ignored file outside the trusted set blocks), `:968` (`move_created` reads `ls-files --others --exclude-standard`, so it never moves an ignored file); guide Edge Case 1 ("`.pytest_cache` is ignored; anything else is moved"). Confidence 100.
Pytest writes `.pytest_cache/` into the checkout root with its own `.gitignore` that holds `*`, so git calls every file in it ignored in any repository, whatever the project's `.gitignore` says. The move step skips it; the next run's `tree_differs` blocks on it.
Scenario: a test-only branch, the run answers SKIP, the hook runs the tests: `☑ fail`. The Supervisor fixes the test and commits (the fix round of `### Admin tag`). The next run answers SKIP: `☐ blocked (ignored files could change the test run: .pytest_cache/.gitignore, …)`. `--retry` blocks on the same files, so the task goes to the user's `/verify`. The same after a first `☑ pass` and any later commit, and in the first run when the model runs the command the `-p` text asks for (`python3 -B -m pytest <path>` "From the repository root") before it answers SKIP, or when anyone ran `pytest` in that worktree without `-p no:cacheprovider` (7 of 28 real worktrees, above).
Probes (both FAILED):

```python
project, checkout, env, _ = t._task(tmp_path, {"tests/test_one.py": t.BAD_TEST})
first = _run(project, checkout, env)                       # ☑ fail, by the hook's test run
tav._git(checkout, "checkout", "-q", "--", ".")            # the row reset of a fix round
t._commit(checkout, "tests/test_one.py", "def test_bad():\n    assert True\n")
tav._stop(project, env); second = t._wait_cells(checkout, None)
```

Printed: `ignored after run 1: ['.pytest_cache/.gitignore', '.pytest_cache/CACHEDIR.TAG', '.pytest_cache/README.md', '.pytest_cache/v/cache/lastfailed', '.pytest_cache/v/cache/nodeids']` and `row 2: ('☐ blocked', '… — blocked (ignored files could change the test run: .pytest_cache/.gitignore, .pytest_cache/CACHEDIR.TAG, .pytest_cache/README.md, .pytest_cache/v/cache/lastfailed, .pytest_cache/v/cache/nodeids)')`. `test_b…`: the stub `claude` leaves `.pytest_cache/.gitignore` and `.pytest_cache/v/cache/nodeids` and answers SKIP, the committed test passes: `☐ blocked`.
Why P1: it fails closed, so the hard rule holds. But item 4 is "Verify leaves no file that breaks the next run", and here the verify run's own step leaves that file; item 1's real verdict is reached once in a worktree and never again. The defect is in the code since `c84b869f` (the rule "any ignored file"); round 3 did not see it. It is the class of R3-1.
Action (the author's choice, with `test_a` as the red test): run the hook's pytest commands with `-p no:cacheprovider` (the argv in `_run_tests`, and the same words in the `-p` text of `verify_request`), so the hook leaves no cache and reads none; and decide `.pytest_cache/` from before the run: with the cache plugin off pytest never reads it, so it can join the trusted set by the reason given for `__pycache__` (a written rule in AC 1 and `tracks.md`, flagged for the owner), or stay a refusal that `tracks.md` names with the hand step (`rm -r .pytest_cache`). Correct Edge Case 1 with it. The ignored `reports/` files of a Stage 4 review in the task's worktree are the second real cause (3 of 28 worktrees); say in `tracks.md` that they block, or trust `reports/*.html`.

### P2 — Recommended

**R4-2. New in `567a6bd6`: when the call's files are moved out of a new folder, the empty folder stays and blocks this run and every later one. Item 4's own case, a stray `skills/verify/`, is one.** `stop_auto_verify.py:726-727`, `:742`, `:746` (the folder rule), `:765-795` (`move_out` removes no folder, R1-9), `:938-940` (the stray move before the call). Confidence 100.
`move_out` leaves the parents of a moved file in place. Since `567a6bd6` an untracked folder with no file in it is a reason for `blocked`. The two rules together: a headless call (or the test run, or the pre-flight stray move) that puts one file into a folder git does not track gives `blocked (untracked folders could change the test run: <folder>/)`, and the folder is still there for the retry and for every later run.
Probes (both FAILED; both pass on the `d3d7e2b8` hook): `test_c…`: the stub `claude` creates `newdir/junk.txt`, the committed test passes: `☐ blocked | … (untracked folders could change the test run: newdir/)`. `test_d…`: an untracked `skills/verify/SKILL.md` is there before the call (the cause of the two "no single verdict line" runs in item 4): the hook moves it, then `☐ blocked | … (untracked folders could change the test run: skills/)`.
Not every real run: the two real T422 runs made no file in the checkout. P2 because it needs that event; it fails closed. It would be P1 for an owner who reads item 4 as "the stray skill case must end with a verdict".
Action: let `move_out` remove a parent folder it emptied only when that folder was not there before the call (keep a list of the folders of `before`, or of the `--directory` listing taken before the call); a folder that was there, empty, before the call still blocks (R3-7) and still stays (R1-9). Add both probes as tests.

### P3 — Optional

R4-3 to R4-5 each give `☑ pass … tests run by hook` for a commit whose own test fails on a clean clone, so each touches the hard rule. Each needs a deliberate step, as R3-5 and R3-6 did. They are listed so that the owner decides.

**R4-3. A folder with a trusted ignored file in it is dropped from the folder rule.** `:741-742`. Probe `test_e…` (FAILED): R3-7's test (`open('out/x.txt', 'w')`), with `out/__pycache__/x.cpython-314.pyc` in the folder: row `☑ pass`. The filter drops `out/` because an ignored path starts with it, and that path is trusted. A real way to this state: a folder whose tracked files left with a branch switch keeps its `__pycache__/`. Action if wanted: drop a listed folder only for an untracked or ignored path in it that itself blocks; a folder that holds only trusted files is then reported.
**R4-4. `core.fsmonitor=<a hook>` hides an edit as `core.trustctime=false` did.** `:675-676` (the 3 settings). Probe `test_f…` (FAILED): a hook that prints a token and no path, two `git status` calls, then a passing edit of the committed failing test: `git status: ''`, row `☑ pass`. `git ls-files -v` does not show the fsmonitor-valid bit (`-f` does). `tracks.md:926` already names `core.fsmonitor` among the config keys another check of the kit refuses. Action if wanted: a fourth entry, `blocked` when `git config --get core.fsmonitor` prints anything but an empty value or a false bool.
**R4-5. A trusted name can be a link to a folder.** `:698-703`. Probe `test_h…` (FAILED): `memory/event-trace/h.jsonl` is a link to a folder outside the checkout with `helper_r4.py`; a committed test puts that path on `sys.path`: row `☑ pass`. Decision 18 already accepts a test that reads a trusted file, so this adds little; `os.path.isfile` and `not os.path.islink` in `_trusted_ignored` would close it.
**R4-6.** The guide's AC 1 (`tasks/TASK_GUIDE_T423.md:61`) does not name decision 20's two new refusals (the 3 git settings, an empty untracked folder); `tracks.md:639-640` does. The report's `Checks:` line still says `37 passed at 1469ee94 … full suites: pending`.
**R4-7.** Tests (R3-3, still open): no test for "untracked files not read (git)" → `blocked` (`:953-954`) nor for "no single merge-base" → `blocked` (`:965-967`). New: the filter line `:742` is pinned only through the reason text of `test_r3_1_only_direct_child_runtime_files_are_trusted` (mutant "no filter": 3 of those cases fail on the words `ignored files could change the test run`, no test names the filter's purpose).

### Needs validation

| File | Line | Lead | Missing fact | Safe check |
|---|---|---|---|---|
| `stop_auto_verify.py` | 650-666 | A tracked submodule with changed or untracked content, under `submodule.<name>.ignore = dirty` or `all` in a committed `.gitmodules`, may not be listed by `git diff-index`; the tests would then run content the commit does not name | whether `diff-index --raw` honours that setting; this repo has no submodule | a fixture with a submodule and that setting |
| `stop_auto_verify.py` | 565-566 | A test that starts `python3 -I` or `-E` drops `PYTHONPYCACHEPREFIX`, so that child loads a `.pyc` from the checkout's trusted `__pycache__` folders (R3-4 again, one process down) | whether any suite of this repo starts such a child for a module with a forged `.pyc`; it needs the forged file of R3-4 | R3-4's probe with the import in a `-I` child |

### Security review (by hand on `210c059a..567a6bd6`; Risk High)

- Phase 1 and 2 (context, comparison with the existing patterns): the two fix commits keep the hook's patterns. The new process calls are `git -C <top> config [--bool] --get <fixed key>` and `git ls-files --others --exclude-standard --directory -z --full-name`: argv lists, no shell, fixed arguments, `GIT_NO_REPLACE_OBJECTS=1`, the 5 s limit, any failure is `blocked`. Neither writes. `tempfile.TemporaryDirectory` makes a private (0700) folder with a random name; only its path goes into the child's environment.
- Phase 3 (the pass is the asset): the record reader is unchanged and sound (round 1). What the tests run is the commit's content, with the written exceptions (decisions 16, 18, 20) and R4-3 to R4-5. Each of those needs write access to the checkout or its git config, which already lets the same actor commit a passing test; none gives a new way to forge a record.
- File move: unchanged since round 2 (no delete, no folder removed, no move through a link).
- No secret, network call or new privilege in the diff. No HIGH or MEDIUM vulnerability in the skill's sense (code execution, injection, data exposure) found.

### Evidence (commands run by the reviewer, 2026-12-14)

| Check | Result | Output |
|---|---|---|
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `76 passed in 40.99s` |
| The test file on the `e68d5fdb` hook / on the `d3d7e2b8` hook | red | `7 failed, 69 passed in 32.25s` / `4 failed, 72 passed in 47.54s` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `567a6bd6` | pass | `2914 passed, 1 skipped, 6 subtests passed in 196.38s (0:03:16)` |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` at `567a6bd6` | pass but the known one | `1 failed, 7139 passed, 7 skipped, 844 subtests passed in 636.72s (0:10:36)` — the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception |
| Reviewer probes `test_r4_probes.py` (25) | 7 failed, 18 passed | failed: `test_a…`, `test_b…` (R4-1), `test_c…`, `test_d…` (R4-2), `test_e…` (R4-3), `test_f…` (R4-4), `test_h…` (R4-5); passed: 17 controls and the scan `test_w`. On the `d3d7e2b8` hook `test_c` and `test_d` pass and `test_a`, `test_b`, `test_e`, `test_f` fail |
| Round 3 probes `test_r3_probes.py` (14) on `567a6bd6` | 1 failed, 13 passed | failed: `test_j…` (R3-7 b, kept by decision 20); the 7 others that failed in round 3 now pass |
| Mutation controls (3, on `git archive 567a6bd6` copies) | 3 killed | `changed = set()`: `1 failed, 75 passed`; no folder filter: `3 failed, 73 passed`; no direct-child rule: `1 failed, 75 passed` |
| Worktree after the review | unchanged but this file | `git status --short`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` under `## Auto decisions` is left uncommitted and in place, as found. The review commit holds only this `## Review round 4` section.

---

## Review round 5

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..55879336` on `feat/t423-verify-run` in `../wt-T423`; the fix round since round 4 is `3af0f6db..55879336` (`55879336`)
Status: ready-for-review
**Verdict: PASS — 0 P0, 0 P1, 0 P2.** 5 P3.

Skills: `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` were both called in this spawn. `security-review` again loaded the diff of the main checkout (branch `main`), so I did its three phases by hand on `210c059a..55879336` and started no sub-task for it. `code-review` Phase 4 (apply safe fixes) was not done: the spawn's rule is "change no code".

Lane check: `python3 scripts/lane_check.py tasks/TASK_GUIDE_T423.md 210c059a...55879336` printed `lane: C2, 10 files, 1660 lines, EXCEEDS (lines 1660 > 500); unpredicted: …` (warn-only, as in rounds 1 to 4).

Probes: `test_r5_probes.py` (15 tests) in the reviewer's scratch folder (`/tmp/claude-1000/s/257802561314/scratchpad/r5b/`), run with the fixtures of `test_t423_verify_run.py` against the worktree (`T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s <file>`). A probe asserts what the guide, the owner's answers or the hard rule want, so a FAILED probe is a finding. Result at `55879336`: 3 failed (R5-1, R5-2, R5-3), 12 passed (11 controls and the read-only scan of the real worktrees). Round 4's probe file was gone; the round 4 leads were probed again where this round needs them. Nothing in the worktree was changed.

### Round 4 findings: status

| Finding | Status at `55879336` | Check |
|---|---|---|
| R4-1 (P1) | **fixed**: the hook inserts `-p no:cacheprovider` after `-m pytest` (`stop_auto_verify.py:583-584`); a root `.pytest_cache/` is trusted (`:696`), owner's answer (guide line 140, decision 21) | `test_r4_1_…` ×2 red on the `567a6bd6` hook; probe `test_a` (a plain `pytest` run in the worktree before the run): `☑ pass`; probe `test_b`, `test_c` (the stub call runs the command `/verify` is asked to run, `verify_record.py:138`, with the cache plugin on): the cache lands at the root, `☑ pass`, for `tests/` and `.claude/hooks/tests/` |
| R4-2 | **fixed** as the owner answered: `remove_new_empties` removes empty folders that were not there before the call (`:731-739`); a stray `skills/verify/` from before still ends `blocked`, recorded (decision 21) | `test_r4_2_…` (the new-folder case) red on `567a6bd6`; control `test_d` (a folder from before stays); see R5-2 for the scope |
| R4-3 | **fixed**: the folder rule walks the tree and compares with the index (`_untracked_folders`, `:722-728`) | `test_r4_3_…` red on `567a6bd6`; see R5-3 for the parent-of-prefix rule |
| R4-4 | **fixed**: any `core.fsmonitor` value but an empty value or a false bool blocks (`:677-689`) | `test_r4_4_…` red on `567a6bd6`; controls `test_g` ×4 (`false`, `0`, `no`, `OFF`: `☑ pass`), `test_h` ×2 (`true`, `00`: `☐ blocked`, fails closed) |
| R4-5 | **fixed**: an ignored file whose real path is not its listed path is never trusted (`:779-781`) | `test_r4_5_…` red on `567a6bd6` |
| R4-6 | guide AC 1 now names the 4 git settings and the folder rule; the `Checks:` line names the 85 tests. Still stale: P3 R5-4, R5-5 | read |
| R4-7 | tests added for "untracked files not read" and "no single merge-base" (both pass on `567a6bd6`, as the author says: the paths existed) | read; both pass |

Red run, on a `git archive 55879336` copy with only `stop_auto_verify.py` replaced by the `567a6bd6` one: `6 failed, 79 passed in 44.27s` (`test_r4_1_…` ×2, `test_r4_2_a_folder_the_move_emptied_is_removed`, `test_r4_3_…`, `test_r4_4_…`, `test_r4_5_…`), as the author reported.

### What holds (checked)

- `-p no:cacheprovider` insertion: the hook's commands have only two shapes, `python3 -B -m pytest <path>` and `bash <path>` (`verify_record.py:138-143`), and the paths passed `SAFE_PATH`, so `pytest` is always the token after `-m`. Pytest applies `addopts` (ini) and `PYTEST_ADDOPTS` before the command line, and `-p` options in order, so a committed `addopts = -p cacheprovider` is overridden by the later `-p no:cacheprovider`; a committed `--lf`, `--ff` or `--sw` then is an unknown option or an error, which is `☑ fail`, never a wrong pass. A `bash` suite that runs pytest itself still has the cache plugin on; it is committed code, so this is the class of decision 18 (a committed test that reads a trusted file).
- `.pytest_cache/` trusted: with the plugin off nothing in pytest reads it; pytest does not collect inside dot folders; Python puts the cwd, not `.pytest_cache/`, on `sys.path`, and reads `.pth` files only in site folders. So a file there (one the headless call wrote included) reaches the test run only through committed code that names it. A `.pytest_cache` that is a link, or a link inside it, is blocked by the R4-5 check (git lists the link itself).
- `remove_new_empties`: it removes only folders that are empty, are not links, and were not in the walk taken before the stray move and the call; `os.walk` does not enter links or `.git`, so it never reaches outside the checkout (control `test_f`: an outside empty folder behind a link the call made is still there). It never removes a tracked folder (git tracks no empty folder, and a tracked folder was in the walk before). When `git` cannot list files before the call (`top` is `None`) nothing is walked and nothing removed. `os.rmdir` deletes no file.
- `core.fsmonitor`: see the table. `git config --get` reads every scope and `GIT_CONFIG_*`, as round 4 checked for the other three keys.
- Hard rule (item 3 of this review): `3af0f6db..55879336` removes no refusal. It trusts one more kind of ignored file (`.pytest_cache/`, the owner's answer) and adds 3 refusals (the folder walk, `core.fsmonitor`, links). A `tests-pass` for a commit whose own tests fail is still reachable only through the written gaps (decisions 16, 18, 20, 21's `.pytest_cache/` when committed code reads it) and the deliberate set-up R5-3 below (P3, the class of R4-3).
- `--retry`, `move_out`, the record reader (`verify_record.py`) and `auto_closeout.py` are unchanged since `567a6bd6` (`git diff --stat 3af0f6db 55879336`: the hook, its test file, `tracks.md`, the guide and this report only).

### Real use (item 4 of this review)

- A second run in the same worktree now reaches the tests: the hook's own test run leaves no `.pytest_cache/` (`test_r4_1_the_test_run_leaves_no_pytest_cache`), and the cache a plain `pytest` run or the headless call leaves is trusted (probes `test_a`, `test_b`, `test_c`: `☑ pass`). In this repo, which has no `pytest.ini`, `pyproject.toml`, `tox.ini` or `setup.cfg`, a plain `python3 -B -m pytest tests/test_ok.py` put the cache at the root in the fixture; every real `.pytest_cache/` under `../wt-*` is at the root too (`find … -name .pytest_cache`: 7, all root).
- The hook's own `untracked()` and `tree_differs()` on the 28 `../wt-*` worktrees today (scan `test_w`, read-only; the own report file excepted): **24 pass, 4 blocked** (round 4: 9 blocked). Blocked: `wt-T358` (`ignored files …: reports/question_T358_20261129T064607.html`), `wt-t163` (`ignored files …: reports/base_failed.txt, …`), `wt-t313` (`ignored files …: reports/t313_pins.log`), `wt-t328` (`untracked files …: experiments/lean-kit/results/patches/…`). The 7 worktrees round 4 found blocked by `.pytest_cache/` alone are now clean. The `reports/` cause is R5-5.

### P0 — Must fix

None.

### P1 — Should fix before merge

None.

### P2 — Recommended

None.

### P3 — Optional

**R5-1. Only a root `.pytest_cache/` is trusted; a cache under `tests/` blocks.** `stop_auto_verify.py:696`. Probe `test_j…` (FAILED): a project with `tests/pytest.ini` (pytest's rootdir is then `tests/`), a plain `pytest` run before the run: `☐ blocked (untracked folders could change the test run: tests/.pytest_cache/, tests/.pytest_cache/v/, tests/.pytest_cache/v/cache/)`. The owner's answer is "Trust it" for an existing `.pytest_cache/`. Not this repo's layout (all 7 real caches are at the root), and it fails closed. Action if wanted: trust a `.pytest_cache/` folder at any depth (the reason given for it holds at any depth), or say in `tracks.md` that only the root one is trusted.

**R5-2. `remove_new_empties` removes every new empty folder, not only those the move emptied.** `:731-739`. Probe `test_e…` (FAILED): the call makes an empty `build/out/` and nothing is moved from it: after the run `build/` is gone, row `☑ pass`. The owner's question was about "folders the hook's move emptied". No file is deleted, and an empty folder the call made would otherwise block, so this only widens a removal of empty folders; a session that makes an empty folder in the same checkout during the run (Edge Case 4) can lose it before it writes into it. Action if wanted: remove only the parents of the paths `move_out` moved, or say "every new empty folder" in the docstring, Edge Case 1 and `tracks.md`.

**R5-3. The parent-of-prefix rule trusts every folder below the two direct-child prefixes.** `_trusted_folder`, `:704-708` (`folder.startswith(prefix)` with `memory/event-trace/` and `.claude/verify-runs/`). Probe `test_i…` (FAILED): an empty `memory/event-trace/fixtures/` in the checkout, a committed test that needs that folder: row `☑ pass`; on a clean clone the test fails. Only direct-child files are trusted there (decision 18), so a subfolder should not be. It needs an empty folder in a kit folder and a test that depends on it, a deliberate set-up, the class of R4-3. The parent half (`.claude/`, `memory/`) is needed and holds: a file in such a folder is still judged by its own rule. Action if wanted: trust a folder below `memory/event-trace/` or `.claude/verify-runs/` only when trusted files explain it, as R4-3 asked for other folders.

**R5-4. Stale wording of the trusted set.** `stop_auto_verify.py:760-761` (`tree_differs` docstring: "any ignored file outside `__pycache__` folders and `.claude/hooks/.state/`, other than a direct-child …"; no `.pytest_cache/`, no link rule), `tasks/TASK_GUIDE_T423.md:61` (AC 1: the same list, no `.pytest_cache/`, no `-p no:cacheprovider`, no removed folders), `docs/claude-md/tracks.md:639` ("and pytest's `.pytest_cache/`, excepted; never their subfolders": the code trusts every file below `.pytest_cache/`, `v/cache/…` included, and must). Action: name the root `.pytest_cache/` (all of it) in all three.

**R5-5. Two lines of the report are stale or unanswered.** (a) The `Checks:` line still gives the full suites at `567a6bd6` (`7139 passed`), not at `55879336`. (b) Round 4's R4-1 action also asked to say in `tracks.md` that a Stage 4 review's ignored `reports/` files block a test-only run, or to trust `reports/*.html`; neither is done nor recorded, and they are now the main real cause of `blocked` (3 of the 4 blocked worktrees above). It fails closed.

### Security review (by hand on `210c059a..55879336`; Risk High)

- Phase 1 and 2 (context, comparison with the existing patterns): the fix commit keeps the hook's patterns: argv lists, no shell, fixed git arguments (`config --get core.fsmonitor`, `ls-files -z --full-name`), `GIT_NO_REPLACE_OBJECTS=1`, the 5 s limit, any git failure is `blocked`. The new file-system code is `os.walk` (no link followed), `os.path.realpath` comparisons and `os.rmdir` on empty folders that are not links; no path from outside the checkout is built (`os.path.join(top, folder)` with folders the walk found).
- Phase 3 (the pass is the asset): the record reader is unchanged and sound (round 1). The content the tests run is the commit's, with the written exceptions (decisions 16, 18, 20, 21) and R5-3. Each needs write access to the checkout or committed code that reads the trusted file, which already lets the same actor commit a passing test; none gives a new way to forge a record. `.pytest_cache/` written by the headless call is not read by the hook's test run (plugin off; not on `sys.path`; not collected).
- No secret, network call or new privilege in the diff. No HIGH or MEDIUM vulnerability in the skill's sense (code execution, injection, data exposure) found.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `85 passed in 44.90s` |
| The test file on the `567a6bd6` hook | red | `6 failed, 79 passed in 44.27s` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `55879336` | pass | `2914 passed, 1 skipped, 6 subtests passed in 195.75s (0:03:15)` |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` at `55879336` | pass but the known one | `1 failed, 7148 passed, 7 skipped, 844 subtests passed in 637.07s (0:10:37)` — the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception |
| Reviewer probes `test_r5_probes.py` (15) | 3 failed, 12 passed | failed: `test_j…` (R5-1), `test_e…` (R5-2), `test_i…` (R5-3); passed: controls `test_a`, `test_b`, `test_c`, `test_d`, `test_f`, `test_g` ×4, `test_h` ×2, and the scan `test_w` |
| Worktree after the review | unchanged but this file | `git status --short`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` is left uncommitted and in place, as found. The review commit holds only this `## Review round 5` section.

---

## Review round 6

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..a5026bd8` on `feat/t423-verify-run` in `../wt-T423` (the whole change; code last changed in `55879336`)
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R6-1), 0 P0.** 0 P2, 2 P3.

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` could not be called, and the trace shows no such call from this agent. I followed `skills/code-review/SKILL.md` by hand (scope, reachability, personas, severity scale at `:22-28`) and the security review phases by hand on `210c059a..a5026bd8`. `code-review` Phase 4 (apply safe fixes) was not done: the spawn's rule is "change no code". Role file: `agents/qa.md` is not in this worktree; I used `agents/reviewer.md`, which holds the same doctrine.

Probes: `test_r6_probes.py` (2 tests) in `/tmp/claude-1000/s/257802561314/scratchpad/r6/`, run with the fixtures of `test_t423_verify_run.py` (`T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s <file>`). A probe asserts what the owner's hard rule wants, so a FAILED probe is a finding. At `a5026bd8`: 1 failed (R6-1), 1 passed (control). Nothing in the worktree was changed.

### Scope since round 5

`git diff --stat 55879336 a5026bd8`: `tasks/TASK_REVIEW_T423.md | 126 +++++++++++++++++++++++++++++++++++++++-------` (1 file). No code, test or doc other than this report changed since round 5. The guide is the same on this branch and on `main` (`git diff a5026bd8 main -- tasks/TASK_GUIDE_T423.md`: empty).

### Round 5 findings and the close-out: status

| Item | Status at `a5026bd8` | Check |
|---|---|---|
| R5-1..R5-5 (P3) | recorded: decision 23, not fixed, a follow-up ticket | the cited line holds: `skills/code-review/SKILL.md:28` "`| **P3** | Style, minor improvement, documentation | Optional |`" |
| Open P0-P2 from rounds 1-5 | none | each round's status table; round 5 P0-P2: none |
| Evidence "New test(s)" / "Verification command run" | true | I ran the command: `85 passed in 46.67s` |
| Evidence "Negative cases" and Demonstration BEFORE | true | `85a839a3` (19:12:39 +0700) changes only the test file, the guide and this report, before `508b4a84` (19:16:34); its test file on the `210c059a` hook (a `git archive 85a839a3` copy): `30 failed, 5 passed in 33.76s`. The per-round counts match rounds 2-5 |
| Evidence "verify" row | true | `.claude/verify-runs/T423-8d2c6aba34d2.log` in the main checkout: `session_id` `797c41ba-e0b0-468a-9b31-fe06ad76aca9`, `"is_error":false`, last lines `verdict: pass` and `T423: moved to Done on …/PROJECT_KANBAN.md`; the log name is commit `8d2c6aba`'s; `8d2c6aba..a5026bd8` changes only this report (same code). The run record in the anchors folder was not read: this session's settings deny `Bash(*harness-anchors*)` |
| Evidence "Full smoke suite" | true at `a5026bd8` | below |
| Demonstration WITNESS | the fact holds, the cited file does not: R6-3 | |

### P0 — Must fix

None.

### P1 — Should fix before merge

**R6-1. A `tests-pass` is written, and the merge gate allows the merge, for a commit whose own test suite fails: a branch that changes a `test_*.py` module that other test files import runs only that file.** `.claude/hooks/lib/verify_record.py:137-138` (`test_run_commands`: a changed `test_*.py` that exists runs alone), `.claude/hooks/stop_auto_verify.py:994-1008` (`run()` runs exactly those commands), `:1009-1012` (`tests-pass`). Confidence 95 (the behaviour is certain and probed; the severity follows R1-1 and R2-1).
In this repo test modules import other test modules: `tests/test_auto_verify.py` is imported by `tests/test_t372_start_stamp_run.py:16`, `tests/test_auto_verify_shell_suites_t368.py:25` and `.claude/hooks/tests/test_t423_verify_run.py:30` (the last one in the other test dir). A branch that changes only `tests/test_auto_verify.py` (rename a fixture helper, fix its own tests, forget the importers) is test-only by git; a SKIP answer sends it to the hook's run of `python3 -B -m pytest tests/test_auto_verify.py`, which passes; the row says `☑ pass … tests run by hook`, the record says `tests-pass`, the gate re-checks only the path class (`record_confirms_pass`), the close-out moves the row and `[admin]` merges a commit whose importers cannot even be collected. On the base hook the same input ends `☐ blocked` and the gate blocks. The owner's hard rule (tasks/TASK_GUIDE_T423.md:33): "it must still refuse when review, verify or tests have not passed". None of the written gaps (decisions 16, 18, 20, 21, 23) covers it: it needs no environment, trusted file, result-file edit or deliberate set-up, only the ordinary mistake.
Probe (`test_r6_probes.py::test_a_a_test_module_other_tests_import_is_changed_alone`, FAILED): the base holds `tests/test_shared.py` (`helper()`) and `tests/test_user.py` (`from test_shared import helper`); the branch renames `helper` to `helper2` in `tests/test_shared.py` alone; the stub `claude` answers SKIP.

```python
project, checkout = tav._project(tmp_path, worktree=True)
# main: tests/test_shared.py (helper) + tests/test_user.py (imports helper); branch: merge main, then
t._commit(checkout, "tests/test_shared.py", SHARED_V2)   # helper -> helper2, its own test passes
tav._stop(project, env); result, notes = tav._wait_row(checkout)
```

Printed at `a5026bd8`: `test-only paths: ['tests/test_shared.py']`, `row: ☑ pass | … tests run by hook (python3 -B -m pytest tests/test_shared.py) — pass`, `record verdict: tests-pass | `pytest tests` on the commit: exit 2`, `gate: ('allow', '')`. The same probe on the `210c059a` hook (`git archive 85a839a3` copy): `row: ☐ blocked | … (SKIP, and git does not show a change of docs-only files)`, `record verdict: blocked`, `gate: ('block', …)`. Control `test_b…` (no importer on the base): `☑ pass`, suite exit 0 (passed).
A model PASS has the same scope (T403 asks the model to run the same commands), but, as R1-1 said, this is a pass the hook decides by itself and signs with a commit hash, where before T423 a SKIP ended `blocked`.
Action (the author's or the owner's choice, with the probe as a red test): (a) when a changed `test_*.py` is imported by another test file at `head` (read-only `git grep` for `import <stem>` / `from <stem> import` in `tests/` and `.claude/hooks/tests/`), run the dir of every importer, as for a helper; or (b) on a test-only SKIP run every test dir that the change touches or that imports a changed file, and accept the cost and R1-13's live-board failure in `.claude/hooks/tests`; or (c) the owner accepts T403's command scope for the hook's pass: a written gap, a decision flagged `⚠ decided for you`, and one sentence in `tracks.md` `### Auto verify (Stop hook)` and AC 1.

### P2 — Recommended

None.

### P3 — Optional

**R6-2. `tracks.md` says the move "removes no folder"; since `55879336` the hook removes new empty folders.** `docs/claude-md/tracks.md:657` ("It deletes nothing and removes no folder"), against `stop_auto_verify.py:731-739` (`remove_new_empties`, `os.rmdir`) and `:858-859`. R5-2 and R5-4 name the docstring, AC 1, Edge Case 1 and `tracks.md:639`, not this line. Action: name the removal of new empty folders here, with R5-2's follow-up.
**R6-3. The Demonstration's WITNESS cites `memory/event-trace/T423.jsonl` for BEFORE; the red run is not in that file.** `tasks/TASK_REVIEW_T423.md` § Demonstration. `T423.jsonl` has no entry between `2026-12-14T12:10:28Z` and `12:17:38Z`; the red run is `memory/event-trace/_untagged.jsonl:13614` (`2026-12-14T12:12:34Z`, `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py`), before the commit of `508b4a84` at `:13630` (`12:16:34Z`). The fact holds (re-run above). Action: cite `_untagged.jsonl:13614`.

### Hard rule re-check (item 2 of this review)

A `tests-pass` row for a commit whose own tests fail is reachable, other than through the written gaps (decisions 16, 18, 20, 21, 23), through R6-1 only. Checked and holding: `record_confirms_pass` (`verify_record.py:349-371`) needs a full-hash `base`, both ancestor checks and a test-only `base..commit` with one test path at least, and every reader goes through it; `auto_closeout.record_gaps` (`:189`) adds `tests-pass` and nothing else; the run's interpreter, `bash` lookup, cache plugin, `PYTHONPYCACHEPREFIX`, tree check and moves are unchanged since round 5. `--retry` (`stop_auto_verify.py:360-390`, `:442-458`): one retry per code, never on `fail`, `pass`, a user's row or the unwritten row; unchanged since round 1's probes.

### Security review (by hand on `210c059a..a5026bd8`; Risk High)

- Phase 1 and 2: no code change since round 5; the patterns round 5 checked hold (argv lists, no shell, fixed git arguments, `GIT_NO_REPLACE_OBJECTS=1`, the 5 s limit, any git failure `blocked`; `os.walk` follows no link; `os.rmdir` on empty folders only).
- Phase 3 (the pass is the asset): the record reader is sound; the content tested is the commit's, with the written exceptions. The scope of what is tested is narrower than the commit's suite: R6-1. It forges no record and needs no write access beyond a normal commit; it is a correctness gap of the pass, not an injection or data exposure.
- No secret, network call or new privilege in the diff. No HIGH or MEDIUM vulnerability in the skill's sense (code execution, injection, data exposure) found.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| `git diff --stat 55879336 a5026bd8` | no code or test | `tasks/TASK_REVIEW_T423.md | 126 +++…`, `1 file changed, 108 insertions(+), 18 deletions(-)` |
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `85 passed in 46.67s` |
| BEFORE: the `85a839a3` test file on the `210c059a` hook (`git archive 85a839a3`) | red | `30 failed, 5 passed in 33.76s` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `a5026bd8` | pass | `2914 passed, 1 skipped, 6 subtests passed in 202.23s (0:03:22)` |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` at `a5026bd8` | pass but the known one | `1 failed, 7148 passed, 7 skipped, 844 subtests passed in 749.85s (0:12:29)` — the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception |
| Reviewer probes `test_r6_probes.py` (2) | 1 failed, 1 passed | failed: `test_a…` (R6-1); passed: control `test_b…`. On the `210c059a` hook `test_a…` passes (`☐ blocked`) |
| Worktree after the review | unchanged but this file | `git status --short --untracked-files=all`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` (inside the template comment under `## Auto decisions`) is left uncommitted and in place, as found. The review commit holds only this `## Review round 6` section.

---

## Review round 7

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..c33b9c86` on `feat/t423-verify-run` in `../wt-T423` (the whole change); the fix round since round 6 is `c2d7fc28..c33b9c86` (`ce428391` red tests, `c33b9c86` fix)
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R7-1), 0 P0.** 1 P2, 4 P3.

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` could not be called, and the trace shows no such call from this agent. I followed `skills/code-review/SKILL.md` by hand (scope, reachability, personas, the severity scale) and the security review phases by hand on `210c059a..c33b9c86`. `code-review` Phase 4 (apply safe fixes) was not done: the spawn's rule is "change no code". Role file: `agents/reviewer.md` (there is no `agents/qa.md`).

Probes: `test_r7_probes.py` (23 tests) in `/tmp/claude-1000/s/257802561314/scratchpad/r7/`, run with `T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s <file>`. Unit probes lift `importer_commands` out of the hook's source with `ast` (the hook calls `main()` at import) and run it on scratch repos; end-to-end probes use the fixtures of `test_t423_verify_run.py`. A probe asserts what the owner's Q200 answer, item 1 or the hard rule wants, so a FAILED probe is a finding; `test_ctl_*` are controls. Result at `c33b9c86`: 13 failed, 10 passed. Nothing in the worktree was changed.

### Round 6 findings: status

| Finding | Status at `c33b9c86` | Check |
|---|---|---|
| R6-1 (P1) | **fixed for the case probed and for this repo's import forms**: `importer_commands` (`stop_auto_verify.py:794-828`) adds `python3 -B -m pytest <folder>` for the folder of each test file at `head` that imports a changed `test_*.py` module (read-only `git grep -l -z -E` on the commit's tree, `tests/` and `.claude/hooks/tests/`); a git failure or an importer path that is not a safe test path is `blocked` (`:1034-1042`). The owner's option 1 (guide line 141). The search is narrower than "a test file that imports a changed test module": R7-1 | round 6 probe `test_a…` now passes (`☑ fail … python3 -B -m pytest tests`, gate `block`); the 5 new tests on the `ce428391` hook: `4 failed, 86 passed` (the 3 `test_r6_1_a_test_file_that_imports…` cases and `test_r6_1_git_grep_that_fails_is_blocked`), as the author reported |
| R6-2 (P3) | fixed in wording: `tracks.md:659-660` "It deletes no file; it removes only an empty folder that its own move emptied and that did not exist before the call". The code removes every new empty folder (`remove_new_empties`, `:731-739`), as R5-2 found: R7-6 | read |
| R6-3 (P3) | fixed: the WITNESS cites `memory/event-trace/_untagged.jsonl` line 13614 | main checkout, line 13614: `2026-12-14T12:12:34Z`, `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py`; line 13630: `12:16:34Z`, the `fix(T423): a test-only SKIP gets the hook's own test run …` commit |
| Decision 24 | cites guide line 141; the quote matches | read |

### What holds (checked)

- `git grep` on a tree is read-only for the index and the working tree (it reads objects only); `-z` with `-l` prints `<sha>:<path>\0`, and the `head:` prefix is cut (`:819-820`); a name without the prefix stays as it is and must still pass `vr.test_path`. Exit 1 (no match) is no importer; any other exit raises (`:812-815`). (One exception, partial clones: R7-5.)
- Forms the pattern finds (controls, passed): `from test_x import …`, `import test_x as y`, `from . import test_x`, `import test_x.sub`, an indented import, `importlib.import_module('test_x')`, a module name with `-` (`re.escape` writes `\-`; git's ERE reads it as `-`). These are all the forms this repo uses: the 78 importer lines in `tests/` and `.claude/hooks/tests/` are `import test_x [as y]` or `from test_x import`.
- An importer that is itself changed runs as itself and its folder runs too; an importer the branch deleted is not in `head`'s tree; a deleted changed module still finds its importers (control: `.claude/hooks/tests/test_u.py` that imports a deleted `tests/test_shared.py` gives `python3 -B -m pytest .claude/hooks/tests`), which closes R6-1 for the delete case as well. An importer outside the two test dirs is not searched (control), which is right: it is not a test.
- A hostile importer path (`tests/x y|z/test_u.py`) raises `ValueError`, and the row note names only the type (`git cannot search for importers of the changed test modules (ValueError)`), so no path text reaches the row; it fails closed. An importer folder that passes `vr.test_path` starts with `tests/` or `.claude/hooks/tests/`, so the argv token can never be read as an option.
- Time: one `git grep` per changed `test_*.py` module, each with the 5 s limit; a time-out raises, which is `blocked`. The importer folders run inside `run_tests`' own one `timeout_s()` deadline (default 1800 s).
- Hard rule, the rest of the change: `record_confirms_pass`, `auto_closeout.record_gaps`, `--retry`, `move_out`, the tree check and `run_tests` are unchanged since round 5 (`git diff c2d7fc28 c33b9c86 -- .claude/hooks/lib`: empty; the hook's diff is `importer_commands` and its call only). The fix removes no refusal and adds one (`blocked` on a git failure).

### P0 — Must fix

None.

### P1 — Should fix before merge

**R7-1. The importer search misses importers, so a `tests-pass` is still written, and the merge gate allows the merge, for a commit whose own test suite fails: (a) a package-style import of a changed `test_*.py` module; (b) a changed test helper not named `test_*.py` that the other test dir imports.** `.claude/hooks/stop_auto_verify.py:803-807` (the pattern: the stem must follow `import` or `from` and white space directly), `:801-802` (only a changed `test_*.py` name is searched). Confidence 90 (both are certain and probed end to end; (b) is masked in this repo today, see below).
This is R6-1's own scenario (change a shared test module, forget an importer) with an ordinary import form or file name. None of the written gaps (decisions 16, 18, 20, 21, 23) covers it.
(a) The pattern needs `import <stem>` or `from <stem>` with nothing between. It misses `from .test_x import …`, `from ..test_x import …`, `from tests.test_x import …`, `import tests.test_x`, `import os, test_x` and `__import__('test_x')` (unit probes `test_a…` ×5, FAILED: each `-> []`). This repo uses none of them today, but the hook ships to every installed project (`MANIFEST:46` `.claude/hooks`), where a `tests/__init__.py` package with `from tests.test_base import …` or `from .test_utils import …` is an ordinary Python layout.
Probe `test_h_hard_rule_a_package_style_importer_is_missed` (FAILED, both forms): `tests/__init__.py`, `tests/test_shared.py` (`helper`), `tests/test_user.py` with `from .test_shared import helper` (or `from tests.test_shared import helper`); the branch renames `helper` in `test_shared.py` alone; the stub `claude` answers SKIP. Printed: `row: ☑ pass | … tests run by hook (python3 -B -m pytest tests/test_shared.py) — pass`, `record: tests-pass | `pytest tests` on the commit: exit 2`, `gate: allow`.
(b) `importer_commands` searches only for changed `test_*.py` names. A changed helper such as `.claude/hooks/tests/guard.py` is a test path (`vr.test_path`), so `test_run_commands` runs its own dir, never the other dir's files that import it. This repo has three such helpers: `tests/cwd_guard.py` (imported by 1 file in `.claude/hooks/tests/`), `.claude/hooks/tests/hook_verify_row.py` and `.claude/hooks/tests/merge_gate_guard.py` (imported by 2 files in `tests/` each).
Probe `test_i_hard_rule_a_helper_imported_from_the_other_test_dir_is_missed` (FAILED): base `.claude/hooks/tests/guard.py` (`g`), `.claude/hooks/tests/test_guard_own.py`, `tests/test_uses_guard.py` (`from guard import g`); the branch renames `g` in `guard.py` alone. Printed: `row: ☑ pass | … tests run by hook (python3 -B -m pytest .claude/hooks/tests/) — pass`, `record: tests-pass | `pytest tests` on the commit: exit 2`, `gate: allow`.
In this repo (b) is masked today, only because both whole-dir runs fail for unrelated reasons under the hook's environment (R7-2): a branch that changes `merge_gate_guard.py` gets `☑ fail` from the live-board test, not from its broken importers. When those 3 tests are fixed, the gap opens here.
Action (the author's or the owner's choice, with the probes as red tests): search for importers of every changed `.py` test path, not only `test_*.py`, and match the stem as a whole word in any `.py` file under the two test dirs (`git grep -l -z -w -F -e <stem> <head> -- 'tests/*.py' '.claude/hooks/tests/*.py'`, or the same with `--no-color`, R7-4). A word match also finds every import form above, `__import__` and a string that names the module; it over-matches comments, which only adds a folder to the run (fail closed). Then say in AC 1 and `tracks.md` "each test `.py` file that names a changed test module".

### P2 — Recommended

**R7-2. In this repo, any test-only branch that changes one of the 37 test modules another test file imports now gets `☑ fail`, also when it is correct: the importer folder is a whole test dir, and each dir has tests that fail under the hook's own environment.** `stop_auto_verify.py:1034-1036` with `:565` (the test run keeps `CLAUDE_AUTO_VERIFY_RUN=1`, decision 13). Confidence 95.
Measured in this worktree: `env -u CLAUDE_PROJECT_DIR CLAUDE_AUTO_VERIFY_RUN=1 python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board tests/test_plugin_names.py` printed `3 failed, 28 passed` (the live-board test and the two `test_plugin_names.py` tests of R1-14). The importer folders in this repo are only `tests` and `.claude/hooks/tests` (a read-only scan with the hook's pattern: 37 of 242 `test_*.py` modules have an importer; 30 of them pull in `.claude/hooks/tests`, about 7150 tests and 10-12 minutes; `tests/test_auto_verify.py` pulls in both dirs). So each such branch fails 100 % of the time while those 3 tests fail.
How often: 242 of the 993 commits that touched `tests/` or `.claude/hooks/tests/` up to `210c059a` touched one of those 37 modules (`git rev-list --count`), so about 1 test-only branch in 4 that changes a test module would hit it. A `fail` is never retried, and the fix round has nothing to fix: every new run fails the same way, so the task goes to the user's `/verify`. It fails closed; the hard rule holds.
Probe `test_f_a_correct_change_to_an_imported_test_module_gets_a_false_fail` (FAILED): the branch only adds a passing test to `test_shared.py`, `test_user.py` still imports it, the folder holds a test that, like the 3 above, fails only under `CLAUDE_AUTO_VERIFY_RUN=1`. Printed: `row: ☑ fail | … (the tests run by hook did not all exit 0: python3 -B -m pytest tests)`; `pytest tests` in a normal shell: `exit 0`.
Decision 13's reason, "it runs the same commands the headless run is asked to run, so it gets the verdict that run would get", no longer holds: `verify_request` (`:504-517`) still asks the model to run only `vr.test_run_commands`, without the importer folders. R6-1's option (b) named this cost; option 1, the one the owner chose, did not.
Action (the owner's call): tell the owner the measured cost of option 1 in this repo and record the answer; or drop `CLAUDE_AUTO_VERIFY_RUN` from the test run's environment (R1-14's action) and fix or mark the live-board test, so a correct branch passes.

### P3 — Optional

**R7-3. A non-`.py` file or a comment that names the module adds its folder; a folder with no tests exits 5, `☑ fail`.** `:808-809` (no `*.py` pathspec). Probe `test_b…` (FAILED): `tests/fixtures/notes.md` with the line `To use it: from test_shared import helper` gives `python3 -B -m pytest tests/fixtures`. This repo has no such file (scan: no non-`.py` match under the two dirs). Fails closed. R7-1's `'*.py'` pathspec closes it.
**R7-4. `color.ui=always` in the user's git config turns every test-only run that has an importer into `blocked`.** `:808-810` (no `--no-color`). `git grep -l` then colours each name, the name fails `vr.test_path`, `ValueError`. Probes `test_d…` (unit, `raised ValueError`) and `test_g_color_ui_always_end_to_end` (FAILED): `row: ☐ blocked | … (git cannot search for importers of the changed test modules (ValueError))`. Control `test_ctl_color_ui_always_with_no_importer_passes` (passed: `☑ pass`): the rest of the hook works under that setting, so the block is the grep's alone. Fails closed. Action: `git grep --no-color`.
**R7-5. In a blob-less partial clone `git grep <tree>` fetches the blobs it reads: a network call and a write to `.git/objects`.** AC 3: "The hook issues no writing git command". Probe `test_e…` (FAILED): `git count-objects -v` in a `--filter=blob:none` clone, before `in-pack: 4 packs: 1`, after `in-pack: 6 packs: 3`. The hook's other git calls read no blob. Not this repo's set-up. Action: `GIT_NO_LAZY_FETCH=1` in the grep's environment (a missing blob then fails the grep, which is `blocked`).
**R7-6. The R6-2 sentence says more than the code does.** `tracks.md:659-660` "it removes only an empty folder that its own move emptied and that did not exist before the call"; `remove_new_empties` (`:731-739`) removes every new empty folder, also one nothing was moved out of (R5-2, a follow-up by decision 23). Action: with R5-2's follow-up, write "every empty folder that did not exist before the call", or narrow the code.

### Hard rule re-check (item 3 of this review)

A `tests-pass` row for a commit whose own tests fail is reachable, other than through the written gaps (decisions 16, 18, 20, 21, 23), through R7-1 only: (a) a package-style, relative, list or `__import__` import of a changed `test_*.py` module (not used in this repo; ordinary in installed projects), and (b) a changed helper not named `test_*.py` that the other test dir imports (3 such helpers here; masked today by R7-2's failing tests). Checked and holding: `record_confirms_pass` (`verify_record.py:349-371`) and every reader through it; `auto_closeout.record_gaps`; the interpreter, `bash` lookup, cache plugin, `PYTHONPYCACHEPREFIX`, tree check and moves (unchanged since round 5); `--retry` (unchanged since round 1's probes).

### Security review (by hand on `210c059a..c33b9c86`; Risk High)

- Phase 1 and 2: the new process call is `git -C <checkout> grep -l -z -E -e <pattern> <head> -- tests/ .claude/hooks/tests/`: an argv list, no shell, `GIT_NO_REPLACE_OBJECTS=1`, the 5 s limit, any failure `blocked`. The pattern is built from a file name that already passed `SAFE_PATH` and `TEST_FILE`, escaped with `re.escape`, passed after `-e`, so it cannot be read as an option. The new test commands are built only from paths that pass `vr.test_path`; the row note names no path from the grep.
- Phase 3 (the pass is the asset): the record reader is unchanged and sound. The scope of what the hook tests is still narrower than the commit's suite: R7-1. It forges no record and needs no write access beyond a normal commit; it is a correctness gap of the pass, not an injection or data exposure. R7-5 is a write to the object store and a network call in partial clones only.
- No secret or new privilege in the diff. No HIGH or MEDIUM vulnerability in the skill's sense (code execution, injection, data exposure) found.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| `git diff --stat c2d7fc28 c33b9c86` | the fix round | `stop_auto_verify.py` 47, `test_t423_verify_run.py` 65, `tracks.md` 7, the guide 3, this report 3 (`5 files changed, 120 insertions(+), 5 deletions(-)`) |
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `90 passed in 57.66s` |
| Red: the `ce428391` test file on the `ce428391` hook (a `git archive ce428391` copy) | red | `4 failed, 86 passed in 52.63s` (the 3 `test_r6_1_a_test_file_that_imports…` cases, `test_r6_1_git_grep_that_fails_is_blocked`) |
| Round 6 probes `test_r6_probes.py` (2) at `c33b9c86` | 2 passed | `test_a…`: `row: ☑ fail … python3 -B -m pytest tests`, `gate: ('block', …)`; control `test_b…`: `☑ pass` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `c33b9c86` | pass | `2914 passed, 1 skipped, 6 subtests passed in 217.74s (0:03:37)` |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` at `c33b9c86` | pass but the known one | `1 failed, 7153 passed, 7 skipped, 844 subtests passed in 738.49s (0:12:18)` — the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception |
| The 3 tests under the hook's test environment (R7-2) | 3 failed | `3 failed, 28 passed in 20.23s` |
| Reviewer probes `test_r7_probes.py` (23) | 13 failed, 10 passed | failed: `test_a…` ×5, `test_h…` ×2, `test_i…` (R7-1), `test_f…` (R7-2), `test_b…` (R7-3), `test_d…`, `test_g…` (R7-4), `test_e…` (R7-5); passed: `test_ctl_*` ×9 and `test_c…` (the `-` name) |
| Worktree after the review | unchanged but this file | `git status --short --untracked-files=all`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` (inside the template comment under `## Auto decisions`) is left uncommitted and in place, as found. The review commit holds only this `## Review round 7` section.

---

## Review round 8

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..a736613b` on `feat/t423-verify-run` in `../wt-T423` (the whole change); the fix round since round 7 is `7079b724..a736613b` (`0d26cb1b` red tests, `a736613b` fix)
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R8-1), 0 P0.** 0 P2, 3 P3.

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` could not be called, and the trace shows no such call from this agent. I followed `skills/code-review/SKILL.md` by hand (scope, reachability, personas, the severity scale) and the security review phases by hand on `210c059a..a736613b`. `code-review` Phase 4 (apply safe fixes) was not done: the spawn's rule is "change no code". Role file: `agents/reviewer.md` (there is no `agents/qa.md`).

Probes, in `/tmp/claude-1000/s/257802561314/scratchpad/r8/`, run with `T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s <file>`: `test_r8_probes.py` (13: unit probes lift `importer_commands` with `ast`; end-to-end probes use the fixtures of `test_t423_verify_run.py`; a FAILED probe is a finding, `test_ctl_*` are controls), `test_r8_scan.py` (read-only scan of this repo at `a736613b`), `test_r8_fix_cost.py` (read-only; the cost of the action below). Result: 8 failed, 5 passed. Nothing in the worktree was changed.

### Round 7 findings: status

| Finding | Status at `a736613b` | Check |
|---|---|---|
| R7-1 (P1) | **fixed for the probed shapes**: `importer_commands` (`stop_auto_verify.py:794-838`) searches every changed test `.py` stem as a whole word (`git grep -l -z -w -F`) in `tests/*.py` and `.claude/hooks/tests/*.py` on the commit's tree, and searches a found non-test helper in turn. A found `test_*.py` is not searched in turn: R8-1 | round 7 probes `test_h…` ×2 and `test_i…` now pass (`☑ fail`, gate `block`); round 7's 5 `test_a…` forms (`import os, test_shared`, `__import__`, `from tests.test_shared`, `import tests.test_shared`, `from ..test_shared`) are now found — they fail only on the folder they expect |
| R7-2 (P2) | **fixed as the owner chose** (Q201, guide line 142): a found `test_*.py` runs alone, a found `conftest.py` runs its folder | round 7 probe `test_f…` passes (no false `☑ fail`); `test_r7_2_only_the_importer_file_runs_not_its_folder` and `test_r7_1_a_conftest_importer_runs_its_folder` hold |
| R7-3 | fixed: pathspecs `*.py` only | round 7 probe `test_b…` passes |
| R7-4 | fixed: `--no-color` (and `--no-pager`) | round 7 probe `test_g…` end to end passes; `test_d…` now returns the file (fails only on the folder it expects) |
| R7-5 | fixed: `GIT_NO_LAZY_FETCH=1` | round 7 probe `test_e…` passes (`count-objects` unchanged) |
| R7-6 | fixed: `tracks.md` "it removes each empty folder that did not exist before the call", which is what `remove_new_empties` does | read |
| Decision 25 | cites `tasks/TASK_GUIDE_T423.md:142` "Importer files only (Recommended)"; the line matches | read |

Round 7's probe file at `a736613b`: 13 failed, 10 passed. I checked the claim: all 13 failures are at the asserts that expect `python3 -B -m pytest tests/sub` (lines 72 ×5, 89 ×5, 111, 127) or `.claude/hooks/tests` (147), and each got the importer file (`['python3 -B -m pytest tests/sub/test_u.py']`). So they fail only on Q201's file-versus-folder choice.

### What holds (checked)

- Word match: git's `-w` retries on the same line (`import test_sharedx, test_shared` is found; control passed); `-F` takes the stem literally (`.` and `-` in a `TEST_FILE` name need no escape); `-e` before the stem, so a stem cannot be read as an option.
- Pathspecs: `tests/*.py` crosses `/` (control: `tests/a/b/c/test_u.py` found); `tests/` does not match `.claude/hooks/tests/`. A file name with glob characters or a space is not `SAFE_PATH`; if it names the stem, `ValueError`, so `blocked` (fails closed; the row note names only the exception type, no path).
- The follow loop: a helper cycle ends (control); `seen` is keyed by stem, which is right, because the grep is by stem whatever the folder, so two helpers with the same name in different folders have the same importers; more than `cap=100` stems raises, so `blocked` (control with a 101-helper chain). In this repo the largest search is 3 greps and 30 commands (`tests/conftest.py`, `.claude/hooks/tests/conftest.py`: 23 commands), 1.4 s for all 248 test `.py` files; no file raises.
- Row note: commands are built only from paths that pass `vr.test_path` and end `.py`; `tests_note` names 12 and `+N more`; `|` and line breaks cannot occur.
- Hard rule, the rest of the change: `record_confirms_pass`, `auto_closeout.record_gaps`, `--retry`, `move_out`, the tree check and `run_tests` are unchanged by the fix round (`git diff 7079b724 a736613b -- .claude/hooks/lib`: empty); the merge gate file is not in `210c059a..a736613b`. The fix round removes no refusal; it adds one (the cap).

### P0 — Must fix

None.

### P1 — Should fix before merge

**R8-1. The importer search still misses test files that import a changed test module, so a `tests-pass` is written, and the merge gate allows the merge, for a commit whose own suite fails: (a) through a found `test_*.py` (it runs alone but is never searched in turn), (b) through a package `__init__.py` that re-exports (searched as `__init__`, but importers name the package), (c) a `*_test.py` importer (pytest's default `python_files` collects it; the hook takes it for a helper and never runs it).** `.claude/hooks/stop_auto_verify.py:829-835`. Confidence 95.
This is R6-1's scenario (change a shared test module, forget an importer); none of the written gaps (decisions 16, 18, 20, 21, 23) covers it, and each importer imports the changed module, so it is inside what Q200/Q201 run.
(a) is real in this repo. `test_r8_scan.py` (an `ast` import graph against the hook's output for each test `.py` file): **81 test files** import a changed module only through another test module and are not run. Example: `.claude/hooks/tests/test_t314_fix_round.py:28` `from test_pre_tool_sensitive_path import write_broad_list`, and `test_t314_backslash_key.py:31` `from test_t314_fix_round import FixRoundTest` (14 more files subclass it); a branch that changes `test_pre_tool_sensitive_path.py` runs `test_t314_fix_round.py`, never the 15 subclasses. The same for `test_stop_auto_mode_check.py` (17 files), `test_admin_tag.py`, `test_merge_gate_t210.py`, `test_agent_ws_t379.py`, `test_invokes_test_runner_flags.py`.
Probes (end to end, all FAILED; the branch changes `helper()` from 1 to 5 in the bottom module and its own test):
- `test_e_hard_rule_transitive_importer_through_a_test_module`: `tests/test_mid.py` imports `helper` and passes; `tests/test_top.py` uses `test_mid.doubled()`. Printed: `row: ☑ pass | … tests run by hook (python3 -B -m pytest tests/test_shared.py; python3 -B -m pytest tests/test_mid.py) — pass`, `record: tests-pass | `pytest tests` on the commit: (1, ['1 failed, 2 passed …'])`, `gate: allow`.
- `test_e_hard_rule_a_package_init_that_re_exports`: `tests/pkg/__init__.py` `from .test_base import helper`, `tests/test_user.py` `from pkg import helper`. Printed: `row: ☑ pass | … (python3 -B -m pytest tests/pkg/test_base.py) — pass`, `record: tests-pass`, suite exit 1, `gate: allow`.
- `test_e_hard_rule_a_star_test_py_importer`: `tests/user_test.py` `from test_shared import helper`. Printed: `row: ☑ pass | … (python3 -B -m pytest tests/test_shared.py) — pass`, `record: tests-pass`, suite exit 1, `gate: allow`.
- Unit forms of the same (`test_u_…` ×3): `importer_commands` returns `[]`, `['python3 -B -m pytest tests/test_mid.py']`, `[]`.
- Control `test_ctl_e_direct_importer_is_run`: the same change with a direct importer ends `☑ fail`, gate `block` (passed).
Action (each with the probes as red tests): (a) also append a found `test_*.py` to `queue` (it still runs alone; Q201 holds). Cost here (`test_r8_fix_cost.py`, the hook's function with that one line added): at most 73 commands for one changed file (`test_merge_gate_evidence.py`), 0 of 248 files over 100 commands; I did not count its greps against `cap=100`. (b) for a found `__init__.py`, search the package folder's name too. (c) treat a found `*_test.py` like `test_*.py` (run it alone and search it), or, if the owner prefers, write it down as a gap in AC 1 and `tracks.md`.

### P2 — Recommended

None.

### P3 — Optional

**R8-2. `GIT_LITERAL_PATHSPECS=1` or `GIT_GLOB_PATHSPECS=1` in the user's environment turns the importer search off with no error.** `stop_auto_verify.py:804-805` (env is `os.environ` plus two variables). Probes `test_p_…` ×2 (FAILED): with `GIT_LITERAL_PATHSPECS=1`, `tests/*.py` is a literal name and the result is `[]`; with `GIT_GLOB_PATHSPECS=1`, `*` stops at `/`, and `tests/sub/test_u.py` is missed (`[]`). A user setting, the class of decision 16 (which names pytest settings only). Action: drop `GIT_LITERAL_PATHSPECS`, `GIT_GLOB_PATHSPECS`, `GIT_NOGLOB_PATHSPECS` and `GIT_ICASE_PATHSPECS` from the grep's env, or record it under decision 16.
**R8-3. No test pins `cap=100` or `--no-pager`.** `test_t423_verify_run.py`. Removing the cap check or `--no-pager` keeps all 100 tests green (by reading; not run as a mutant). My control `test_ctl_more_than_cap_modules_raises` (a 101-helper chain) could be the test.
**R8-4. Stale wording.** `stop_auto_verify.py:1044` "R6-1: a test file that imports a changed test module runs too (its folder)": since Q201 it runs the file. The `Checks:` line under `## Auto decisions` still gives `85 passed at 55879336` and the suites at `55879336` (R5-5 class).

### Hard rule re-check (item 3 of this review)

A `tests-pass` row for a commit whose own tests fail is reachable, other than through the written gaps (decisions 16, 18, 20, 21, 23) and Q201's file-only scope (an unrelated failing test beside an importer), through R8-1 (a importer reached through a test module — 81 such files in this repo today; b a package re-export; c a `*_test.py` importer) and R8-2 (a user git pathspec variable). Checked and holding: `record_confirms_pass` and every reader through it; `auto_closeout.record_gaps`; the interpreter, `bash` lookup, cache plugin, `PYTHONPYCACHEPREFIX`, tree check and moves; `--retry`.

### Security review (by hand on `210c059a..a736613b`; Risk High)

- Phase 1 and 2: the changed process call is `git -C <checkout> --no-pager grep --no-color -l -z -w -F -e <stem> <head> -- tests/*.py .claude/hooks/tests/*.py`: an argv list, no shell, `GIT_NO_REPLACE_OBJECTS=1`, `GIT_NO_LAZY_FETCH=1`, the 5 s limit, any failure `blocked`. The stem comes from a path that passed `vr.test_path`, after `-e`, as a fixed string. Found paths must pass `vr.test_path` and end `.py` before they become a command or a queue entry; the row note names no unchecked text. The loop is bounded (`seen`, `cap`).
- Phase 3 (the pass is the asset): the record reader is unchanged and sound. The scope of what the hook tests is still narrower than the importers of the changed modules: R8-1. It forges no record and needs no write access beyond a normal commit; it is a correctness gap of the pass, not an injection or data exposure. R8-2 needs the user's own environment.
- No secret, network call or new privilege in the diff. No HIGH or MEDIUM vulnerability in the skill's sense (code execution, injection, data exposure) found.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| `git diff --stat 7079b724 a736613b` | the fix round | `stop_auto_verify.py` 50, `test_t423_verify_run.py` 104, `tracks.md` 12, the guide 3, this report 1 (`5 files changed, 137 insertions(+), 33 deletions(-)`) |
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `100 passed in 76.69s (0:01:16)` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `a736613b` | pass | `2914 passed, 1 skipped, 6 subtests passed in 224.59s (0:03:44)` |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` at `a736613b` | pass but the known one | `1 failed, 7163 passed, 7 skipped, 844 subtests passed in 871.97s (0:14:31)` — the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception |
| Round 7 probes `test_r7_probes.py` (23) at `a736613b` | 13 failed, 10 passed | the 13 fail only on the folder they expect (Q201); `test_h…` ×2, `test_i…`, `test_f…`, `test_b…`, `test_g…`, `test_e…` now pass |
| Reviewer probes `test_r8_probes.py` (13) | 8 failed, 5 passed | failed: `test_e…` ×3, `test_u…` ×3 (R8-1), `test_p…` ×2 (R8-2); passed: `test_ctl_*` ×5 (same-line word match, nested folders, helper cycle, cap, direct importer) |
| Scan `test_r8_scan.py` (read-only, this repo) | 81 misses | `transitive importers (ast) the hook does not run: 81`; max 30 commands, 3 greps, 1.4 s in all, nothing raised |
| Cost `test_r8_fix_cost.py` (read-only) | fits | following found test files too: max 73 commands, `files with > 100 commands: 0 of 248` |
| Worktree after the review | unchanged but this file | `git status --short`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` (inside the template comment under `## Auto decisions`) is left uncommitted and in place, as found. The review commit holds only this `## Review round 8` section.

---

## Review round 9

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..dc9cc19a` on `feat/t423-verify-run` in `../wt-T423` (the whole change); the fix round since round 8 is `a614bcf5..dc9cc19a` (`0968d66c` red tests, `dc9cc19a` fix)
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R9-1), 0 P0.** 0 P2, 2 P3.

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` could not be called, and the trace shows no such call from this agent. I followed `skills/code-review/SKILL.md` by hand (scope, reachability, personas, the severity scale) and the security review phases by hand on `210c059a..dc9cc19a`. `code-review` Phase 4 (apply safe fixes) was not done: the spawn's rule is "change no code". Role file: `agents/reviewer.md` (there is no `agents/qa.md`).

Probes, in `/tmp/claude-1000/s/257802561314/scratchpad/r9/`, run with `T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s <file>`: `test_r9_probes.py` (6: unit probes lift `importer_commands` with `ast`; end-to-end probes use the fixtures of `test_t423_verify_run.py` / `test_auto_verify.py` with a stub `claude` that answers SKIP; a FAILED probe is a finding, `test_ctl_*` are controls), `test_r9_false_fail_scan.py` (read-only scan of this repo), `time_many.py` (wall time of the largest command list). Result of the probes: 3 failed, 3 passed. Nothing in the worktree was changed.

### Round 8 findings: status

| Finding | Status at `dc9cc19a` | Check |
|---|---|---|
| R8-1 (P1) | **fixed for the three probed shapes**: a found `test_*.py` or `*_test.py` runs alone and is queued (`stop_auto_verify.py:836-838`); a queued `__init__.py` is searched by its package folder's name (`:813-814`). Inside Q201: each found test file still runs alone; a `conftest.py` still runs its folder (`:839-840`). Gap left: R9-1 | round 8 probes `test_r8_probes.py`: `13 passed` (were 8 failed); round 8 scan at `dc9cc19a`: `transitive importers (ast) the hook does not run: 0` (was 81), `raised: []` |
| R8-2 (P3) | fixed: `GIT_LITERAL_PATHSPECS`, `GIT_GLOB_PATHSPECS`, `GIT_NOGLOB_PATHSPECS`, `GIT_ICASE_PATHSPECS` are dropped from the grep's env (`:807-809`) | round 8 probes `test_p…` ×2 pass; new test `test_r8_2_…` ×4 |
| R8-3 (P3) | fixed: `test_r8_3_more_modules_than_the_cap_raises` (cap mechanism, with `cap=1`; the default 100 is not pinned, which is fine) and `test_r8_3_the_search_runs_with_no_pager_and_no_colour` | read; red on the `0968d66c` hook (below) |
| R8-4 (P3) | fixed: the comment at `:1052` names the file (Q201); the `Checks:` line names 109 tests and each red run. The Evidence table rows still give 85 tests and `55879336`: R9-3 | read |
| Decision 26 | cites `tasks/TASK_GUIDE_T423.md:33`; the quote matches. The measure it gives (248 files, none over 100, at most 73 commands) matches mine | round 8 scan: `max commands: 73`, `test_merge_gate_evidence.py 75 greps 73 commands` |

Red claim checked: the `0968d66c` tests on the `0968d66c` hook (a `git archive` copy), `-k r8_`: `6 failed, 3 passed` (`test_r8_1_…` ×3, `test_r8_2_…[GIT_LITERAL_PATHSPECS]`, `[GIT_NOGLOB_PATHSPECS]`, `test_r8_3_more_modules_than_the_cap_raises`), as the author reported.

### What holds (checked)

- `seen` keyed by stem is right: the grep is by stem only, so two files with one stem (or an `__init__.py` whose folder has the name of a module) have the same importers; a cycle of test files ends (round 8 control, and `test_r8_3_…`: `test_a` ↔ `test_b` chain).
- The `__init__.py` stem: every queued path passed `vr.test_path`, so it holds a `/`; `rsplit("/", 2)[-2]` is the package folder (`tests/pkg/__init__.py` → `pkg`, `.claude/hooks/tests/__init__.py` → `tests`). The `if current.count("/") >= 1 else stem` branch can never take its `else` (dead code, harmless).
- Pathspec variables: with the four dropped, `tests/*.py` is git's default glob again (`*` crosses `/`). The other env the grep inherits (`GIT_DIR`, `GIT_CONFIG_*`) can only make the grep fail or find more: `-F`, `-w`, `-l`, `-z`, `--no-color` are on the command line and override config.
- Cost in this repo: 248 test `.py` files, no raise, at most 75 greps (cap 100) and 73 commands, 8.1 s for all 248 searches. The always-failing tests under the hook's env (R7-2: the live-board test, the 2 `test_plugin_names.py` tests) are reached from 9 of 248 changed files at `dc9cc19a` and at `a736613b` alike: the R8-1 follow adds no false `☑ fail` here (`test_r9_false_fail_scan.py`).
- Run time: the 73 commands of the largest list (a branch that changes `test_merge_gate_evidence.py`), run the way `_run_tests` runs them, took `TOTAL 728.7s` (with the `tests` suite running beside it), under the 1800 s default of `run_tests`' own deadline. A time-out is `blocked` (fails closed). Two of the 73 exited non-zero: the live-board test (R7-2, known) and `test_t423_verify_run.py` (`1 failed, 108 passed in 91.35s` under that load); the same file under the same env alone: `109 passed in 88.84s`, so I record it as a load flake, not a finding.
- Hard rule, the rest of the change: `git diff a736613b dc9cc19a -- .claude/hooks/lib .claude/hooks/pre_bash_block_unsafe_merge.py` is empty; `record_confirms_pass`, `auto_closeout.record_gaps`, `--retry`, `move_out`, the tree check and `run_tests` are unchanged since round 5; the merge gate file is not in `210c059a..dc9cc19a`. The fix round removes no refusal; the cap can now refuse more often (R9-2), which fails closed.

### P0 — Must fix

None.

### P1 — Should fix before merge

**R9-1. A test file that takes the changed module through its own package with a relative import (`from . import helper`, `from .. import helper`) is not run, so a `tests-pass` is written, and the merge gate allows the merge, for a commit whose own suite fails.** `.claude/hooks/stop_auto_verify.py:813-814` (a found `__init__.py` is searched only by its package folder's name). Confidence 95 (probed end to end).
The importer imports the changed module through another file (the package's `__init__.py`), so it is inside Q200/Q201 and the hard rule (`tasks/TASK_GUIDE_T423.md:33`); none of the written gaps (decisions 16, 18, 20, 21, 23) covers it. It is R8-1 (b) with the relative form of the same import: inside a package, `from . import helper` names neither the module nor the package.
Probe `test_e_hard_rule_relative_import_of_a_re_exporting_package` (FAILED): base `tests/pkg/__init__.py` `from .test_base import helper`, `tests/pkg/test_base.py` (`helper()` returns 1, its own test), `tests/pkg/test_user.py` `from . import helper` with `assert helper() == 1`; the branch changes `helper()` to 5 and its own test in `test_base.py` alone; the stub `claude` answers SKIP. Got: `('☑ pass', '… tests run by hook (python3 -B -m pytest tests/pkg/test_base.py) — pass', 1, 'allow')`; printed `record: tests-pass | `pytest tests` on the commit: (1, ['1 failed, 1 passed in 0.01s'])`, `gate: allow`. Unit form `test_u_relative_import_of_the_package_that_re_exports` (FAILED): `importer_commands` returns `[]`.
Controls (passed): the absolute form `from pkg import helper` (R8-1 b) is found (`['python3 -B -m pytest tests/test_user.py']`) and ends `☑ fail`, gate `block`.
Reach: this repo has no `__init__.py` under the test dirs, so not here today; the hook ships to every installed project (`MANIFEST:46` `.claude/hooks`), where a test package with shared code in `__init__.py` is an ordinary layout.
Action (the probes as red tests): a found or changed `__init__.py` also runs the test files of its own package folder (the only files a relative import of the package can come from), for example as a `conftest.py` runs its folder; or search those files for a relative import (`from .`). Note for the owner: R6-1, R7-1, R8-1 and R9-1 are one class — a word search does not see every way Python reaches a module — and each round found one more form. If the owner wants the chain to end, the remaining forms (dynamic names, `sys.modules` tricks) could be written down as a gap in AC 1 and `tracks.md`, as decisions 16 and 20 did; that is the owner's choice, not mine.

### P2 — Recommended

None.

### P3 — Optional

**R9-2. A package with a common-word name (a top-level `tests/__init__.py` is searched as `tests`) now ends `blocked` past 100 word hits, because each hit is a test file that is queued (R8-1 a).** `:813-814` with `:836-838` and `:818-819`. Probe `test_u_a_test_root_init_searched_as_tests_hits_the_cap` (FAILED): `tests/__init__.py` re-exports from `tests/test_base.py`, one real importer `tests/test_user.py` (`from tests import helper`), and 101 test files whose docstring holds the word `tests`: `raised RuntimeError('too many modules to search for importers')`, so the caller writes `blocked`. Control with 90 such files: 91 commands, no raise. Fails closed; the hard rule holds. Not this repo's layout (no `__init__.py`); here the largest search is 75 of 100 greps (`test_merge_gate_evidence.py`), so the cap has 25 modules of room as the suite grows. Action: none needed for the rule; if the owner wants fewer false `blocked`, R9-1's folder action makes the name search of a test-root `__init__.py` unneeded.
**R9-3. The Evidence table is stale.** `tasks/TASK_REVIEW_T423.md` Evidence rows "New test(s)…" and "Verification command run" give `85 passed` at `55879336`, "Full smoke suite" gives the suites at `55879336`, and "Review scope" names rounds 1-5; the tip is `dc9cc19a` with 109 tests. The R5-5 class, a follow-up by decision 23. Separately, `## Auto decisions` holds `Closed: row moved to Done 2026-12-15 — auto verify pass (… commit 8d2c6aba…)` from before rounds 6-9; whether the board row should still read Done while fix rounds go on is the Supervisor's call (Hard-Stop Gate 3), not checked here.

### Hard rule re-check (item 3 of this review)

A `tests-pass` row for a commit whose own tests fail is reachable, other than through the written gaps (decisions 16, 18, 20, 21, 23) and Q201's file-only scope, through R9-1 only (a relative import of a package that re-exports the changed module). Checked and holding: R8-1's three shapes (round 8 probes, 13 passed; scan: 0 transitive misses in this repo); R8-2's pathspec variables; `record_confirms_pass` and every reader through it; `auto_closeout.record_gaps`; the interpreter, `bash` lookup, cache plugin, `PYTHONPYCACHEPREFIX`, tree check and moves; `--retry`. Not claimed (no probe, outside the Python-import wording of Q201): a changed test module loaded as a plugin by a tracked pytest config (`addopts = -p …`) whose fixtures another test file uses by name.

### Security review (by hand on `210c059a..dc9cc19a`; Risk High)

- Phase 1 and 2: the changed process call is `git -C <checkout> --no-pager grep --no-color -l -z -w -F -e <stem> <head> -- tests/*.py .claude/hooks/tests/*.py`: an argv list, no shell, `GIT_NO_REPLACE_OBJECTS=1`, `GIT_NO_LAZY_FETCH=1`, the four `GIT_*_PATHSPECS` dropped, the 5 s limit, any failure `blocked`. The stem comes from a path that passed `vr.test_path` (or its package folder name, a part of such a path), after `-e`, as a fixed string. Found paths must pass `vr.test_path` and end `.py` before they become a command or a queue entry; the row note names no unchecked text. The loop is bounded (`seen`, `cap`).
- Phase 3 (the pass is the asset): the record reader is unchanged and sound. The scope of what the hook tests is still narrower than the importers of the changed modules: R9-1. It forges no record and needs no write access beyond a normal commit; it is a correctness gap of the pass, not an injection or data exposure.
- No secret, network call or new privilege in the diff. No HIGH or MEDIUM vulnerability in the skill's sense (code execution, injection, data exposure) found.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| `git diff --stat a614bcf5 dc9cc19a` | the fix round | `stop_auto_verify.py` 18, `test_t423_verify_run.py` 96, `tracks.md` 7, the guide 2, this report 3 (`5 files changed, 116 insertions(+), 10 deletions(-)`) |
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `109 passed in 86.87s (0:01:26)` |
| Red: the `0968d66c` tests on the `0968d66c` hook (`git archive` copy), `-k r8_` | red | `6 failed, 3 passed, 100 deselected in 12.66s` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` at `dc9cc19a` | pass | `2914 passed, 1 skipped, 6 subtests passed in 204.06s (0:03:24)` |
| `.claude/hooks/tests` at `dc9cc19a`, run in three parts (122 `test_*.py` files: 1-45, 46-90, 91-122) | pass but the known one | `1 failed, 4588 passed, 7 skipped, 25 subtests passed in 171.77s`; `1516 passed, 244 subtests passed in 164.45s`; `1068 passed, 575 subtests passed in 399.56s` — together 7172 passed, 1 failed, 7 skipped (the author's count); the failure is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, the live board, AC 7's exception |
| Round 8 probes `test_r8_probes.py` (13) at `dc9cc19a` | 13 passed | `13 passed in 9.52s` |
| Round 8 scan `test_r8_scan.py` at `dc9cc19a` | 0 misses | `max commands: 73 total seconds: 8.1`, `raised: []`, `transitive importers (ast) the hook does not run: 0` |
| Reviewer probes `test_r9_probes.py` (6) | 3 failed, 3 passed | failed: `test_u_relative_import…`, `test_e_hard_rule_relative_import…` (R9-1), `test_u_a_test_root_init…` (R9-2); passed: `test_ctl_*` ×3 |
| `test_r9_false_fail_scan.py` (read-only) | no new false fails | `a736613b: 9 of 248 …`, `HEAD: 9 of 248 …`, `new at HEAD: 0` |
| `time_many.py` (73 commands, the hook's env) | inside the limit | `TOTAL 728.7s for 73 commands; limit 1800s; non-zero: 2` (live board; a load flake, see above) |
| Worktree after the review | unchanged but this file | `git status --short --untracked-files=all`: ` M tasks/TASK_REVIEW_T423.md` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` (inside the template comment under `## Auto decisions`) is left uncommitted and in place, as found. The review commit holds only this `## Review round 9` section.

## Review round 10

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..bc65ed76` on `feat/t423-verify-run` in `../wt-T423` (the whole change); the fix round since round 9 is `3155e81e..bc65ed76` (`e45623c2` red test, `dbdb2108` fix, `bc65ed76` Evidence rows)
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R10-1), 0 P0.** 1 P2, 2 P3. R10-1 turns on one reading of the written gap (owner Q205); see its last paragraph.

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` could not be called, and the trace shows no such call from this agent. I followed `skills/code-review/SKILL.md` by hand (scope, personas, severity, confidence gate) and the security review phases by hand on `210c059a..bc65ed76`. Phase 4 (safe fixes) not done: the spawn's rule is "change no code". `lane_check.py`: `lane: C2, 10 files, 1997 lines, EXCEEDS (lines 1997 > 500); unpredicted: …` (warn-only; the guide names no file list).

Probes, in `/tmp/claude-1000/s/257802561314/scratchpad/r10/`, run with `T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s -rA <file>`: `test_r10_probes.py` (10: unit probes lift `importer_commands` with `ast`; end-to-end probes use the fixtures of `test_t423_verify_run.py` / `test_auto_verify.py`, stub `claude` answers SKIP, then run `pytest tests` on the commit and the merge gate; a FAILED probe is a finding, `test_ctl_*` are controls) and `test_r10_scan.py` (read-only, this repo). Nothing in the worktree was changed but this file.

### Round 9 findings: status

| Finding | Status at `bc65ed76` | Check |
|---|---|---|
| R9-1 (P1) | **fixed**: a found `__init__.py` runs its package folder and is still queued by its package name (`stop_auto_verify.py:839-842`); docstring `:802`, `tracks.md:633-634`, AC 1 updated | round 9 probe `test_e_hard_rule_relative_import_of_a_re_exporting_package` now PASSES: `row: ☑ fail … (… python3 -B -m pytest tests/pkg)`, `record: fail`, `gate: block`; unit `test_u_relative_import…` now returns `['python3 -B -m pytest tests/pkg']` (the probe asserted the old file-shape, so it reads FAILED; the folder covers `tests/pkg/test_user.py`). New test `test_r9_1_…` red on the `e45623c2` hook (`git archive` copy): `1 failed, 109 deselected` |
| R9-2 (P3) | in the written gap (Q205: "a package named like a common word can reach the 100-module limit, and the run then ends `blocked`"), as decision 27 says; still fails closed | `test_u_a_test_root_init…` still raises `RuntimeError('too many modules to search for importers')` → `blocked` |
| R9-3 (P3) | partly fixed: "Verification command run", "Full smoke suite" rows give `dbdb2108` with 110 tests and the full suites. Left stale: R10-4 | read |
| Decision 27 | cites `tasks/TASK_GUIDE_T423.md:143`; the quote matches; its measure matches mine (below) | read, scan |

### What holds (checked)

- Folder runs stay inside the test folders: a found file must pass `vr.test_path` and end `.py` (`:833`), so `found.rsplit('/', 1)[0]` is a folder under `tests/` or `.claude/hooks/tests/`. Control `test_ctl_init_folder_runs_stay_inside_the_test_dirs` (an `__init__.py` at both test roots and in `tests/pkg`, with a `pkg` ↔ `tests` import cycle) PASSES: every command target is under `vr.TEST_DIRS`, and the loop ends (`seen` keyed by stem, bounded by `cap`).
- Cost on this repo (`test_r10_scan.py` at `bc65ed76`): `248 .py files under the test dirs, 242 test_*.py, 0 __init__.py`; `total greps: 1699 | max greps: 75 .claude/hooks/tests/test_merge_gate_evidence.py | max commands: 73 | total commands: 1579`; `folder commands from importers: ['.claude/hooks/tests', 'tests']` (both from `conftest.py`, as before R9-1); `commands outside the test dirs: []`; `calls that are not git grep: []`; `raised: []`; `total seconds: 10.6`. The fix changes nothing here (no `__init__.py`); the cap keeps 25 modules of room.
- Hard rule, rest of the change: `git diff --stat 3155e81e bc65ed76 -- .claude/hooks/lib .claude/hooks/pre_bash_block_unsafe_merge.py` is empty; the merge gate file is not in `210c059a..bc65ed76`. The fix only adds commands, which fails closed.
- `-w` finds a later whole word on a line after a longer one (`import test_base_old, test_base`): control PASSES.

### P0 — Must fix

None.

### P1 — Should fix before merge

**R10-1. A test file that pytest collects through a `python_files` setting (for example `*_tests.py`, the pytest-django style) and that imports the changed module is found, taken for a helper, and never run; the hook writes `tests-pass` and the gate allows the merge for a commit whose suite fails.** `.claude/hooks/stop_auto_verify.py:836-845` (only `test_*.py` / `*_test.py` get a command; any other found `.py` goes to `else: queue.append(found); continue`). Confidence 100 (probed end to end).
Probe `test_e_hard_rule_python_files_config` (FAILED): base `pytest.ini` `python_files = test_*.py *_tests.py`, `tests/test_base.py` (`helper()` 1, its own test), `tests/user_tests.py` `from test_base import helper` + `assert helper() == 1`; the branch changes `helper()` to 5 and its own test in `tests/test_base.py` alone. Got `('☑ pass', '… tests run by hook (python3 -B -m pytest tests/test_base.py) — pass', 1, 'allow')`, printed `record: tests-pass | `pytest tests` on the commit: (1, ['1 failed, 1 passed in 0.01s'])`, `gate: allow`. Unit `test_u_a_test_file_collected_by_python_files_config` (FAILED): `importer_commands` returns `[]`.
Gap reading: the written gap (`tracks.md:635`, AC 1) covers "a module that pytest loads from its configuration (`-p`, `pytest_plugins`)" and says such importers "are not found". Here the importer *is* found, by the word search the gap describes, and dropped because its name is not a default pytest pattern; `python_files` is not named. R8-1 (c) (`*_test.py`) was the same class and was P1. If the owner reads "loads from its configuration" as covering `python_files`, this finding is inside the gap and the verdict is PASS; either way the gap text should name it.
Action (owner's choice): (a) write `python_files` into the gap (one clause in AC 1 and `tracks.md:635`); or (b) run a found helper alone too when it defines a `test` function (pytest collects an explicitly given path whatever `python_files` says), as a red test from this probe.

### P2 — Recommended

**R10-2. An importer reached through a tracked symlink module (`tests/alias.py` → `test_base.py`) is not run: `git grep` on a tree reads regular blobs only, so the link is never found and `alias` never searched.** `:820-822`. Confidence 100. Probe `test_e_hard_rule_symlinked_alias` (FAILED): base holds the link and `tests/test_user.py` `from alias import helper`; the branch changes `tests/test_base.py`. Got `☑ pass`, `record: tests-pass`, `pytest tests` `1 failed, 1 passed`, `gate: allow`. Check: `git grep -l -w -F -e test_base HEAD -- "tests/*.py"` printed nothing while `ls-tree` shows `120000 blob … tests/alias.py`. Outside the gap's words (the link is a `*.py` path under the test folders, imported by a literal name), but the link must already be on the default branch, and `vr.test_only_change` already refuses a branch that adds one. Action: write it into the gap, or make `importer_commands` raise (→ `blocked`) when `git ls-tree -r <head> -- <test dirs>` lists a `120000` `.py` entry.

### P3 — Optional

**R10-3. An import that spells the module name in another Unicode form Python folds by NFKC (`from ｔest_base import helper`, fullwidth `ｔ`; PEP 3131) is not found by the fixed-string grep.** Confidence 100. Probe `test_e_hard_rule_nfkc_spelling` (FAILED): `☑ pass`, `tests-pass`, `pytest tests` `1 failed, 1 passed`, `gate: allow`. Adversarial only: the importer must already be on the default branch. Action: one gap clause ("a module name spelled with non-ASCII letters"), or none.
**R10-4. Stale text.** `## Auto decisions` `Checks:` (line 78) still says `109 passed after the round 8 fix`; the Evidence row "New test(s)…" says `110 tests at dbdb2108` but pastes `85 passed in 45.82s … 55879336`; "Review scope" names rounds 1-5. The facts at `bc65ed76` are below.

Note, not a T423 finding: a branch that changes a docs-only file (`README.md`) and an unrelated test gets `tests-pass` while a base test that reads `README.md` fails (`test_e_note_docs_file_a_test_reads`: `☑ pass`, `tests-pass`, `pytest tests` exit 1, `gate: allow`). The same docs change alone is already a `skip-pass` (T289, `tracks.md` "A task with no runtime surface"), so T423 adds no route; this repo has 144 test files that name such paths. For the owner if T289's rule should be revisited.

### Hard rule re-check (item 2 of this review)

Outside the written gaps (decisions 16, 18, 20, 21, 23; Q201 file scope; Q205), a `tests-pass` row for a commit whose own tests fail is reachable through R10-1 (custom `python_files`), R10-2 (symlink module) and R10-3 (NFKC spelling), each probed end to end with `gate: allow`. Checked and holding: R9-1 (relative import), R8-1's three shapes, `-w` on a line with a longer word, folder runs inside the test folders, the cap, `record_confirms_pass` and every reader through it (unchanged since round 5).

### Security review (by hand on `210c059a..bc65ed76`; Risk High)

- Phase 1 and 2: the fix adds no process call; the new folder command is built from a path that passed `vr.test_path` and ends `.py`, run as an argv list with no shell, as a `conftest.py` folder is. No new input reaches a command.
- Phase 3: the asset is the `tests-pass` record; it is never forged (same writer, same reader); R10-1..R10-3 make the pass's test scope narrower than the importers, a correctness gap of the pass, not injection or data exposure.
- No secret, network call or new privilege. No HIGH or MEDIUM vulnerability in the skill's sense.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| `git diff --stat 3155e81e bc65ed76` | the fix round | `stop_auto_verify.py` 6, `test_t423_verify_run.py` 11, `tracks.md` 5, the guide 3, this report 9 (`5 files changed, 25 insertions(+), 9 deletions(-)`) |
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `110 passed in 107.60s (0:01:47)` — matches the Evidence row's `110 passed` |
| Red: `-k r9_1` on the `e45623c2` copy (old hook) | red | `1 failed, 109 deselected in 2.96s` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` (alone) | pass | `2914 passed, 1 skipped, 6 subtests passed in 201.36s (0:03:21)` — matches the Evidence row. A first run beside the hooks suite, with `/tmp` at 78% and `/` at 99%, gave `6 failed, 2906 passed, 1 skipped, 2 errors`; not counted |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` | 1 failed after rerun | first run (beside the `tests` suite, low disk): `31 failed, 7141 passed, 7 skipped, 2 errors, 844 subtests passed in 1106.68s`, failures such as `error: failed to write new configuration file …/.git/config.lock`; the 8 files with a failure or error rerun alone: `1 failed, 1469 passed in 80.87s` — the one is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (live board, AC 7). Total 7174 tests, 1 failed: matches the Evidence row's `1 failed, 7173 passed, 7 skipped` |
| Round 9 probes `r9/test_r9_probes.py` | R9-1 fixed | `test_e_hard_rule_relative…` PASSED, `test_ctl_e_…` PASSED; the 4 unit probes assert the old exact command lists (now a `tests/pkg` or `tests` folder command is added); `test_u_a_test_root_init…` still raises (R9-2, in the gap) |
| `r10/test_r10_probes.py` | 7 failed, 3 passed | failed: `test_u_/test_e_` symlink (R10-2), NFKC (R10-3), `python_files` (R10-1), `test_e_note_docs…` (note); passed: `test_ctl_word_search…`, `test_ctl_init_folder_runs…`, `test_ctl_e_r9_relative_import_folder_run` |
| `r10/test_r10_scan.py` (read-only) | inside the cap | see "What holds" |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` (inside the template comment under `## Auto decisions`) is left uncommitted and in place, as found. The review commit holds only this `## Review round 10` section.

## Review round 11

Agent: reviewer (fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..55e1d0fc` on `feat/t423-verify-run` in `../wt-T423`; the fix round since round 10 is `a9ca5bb4..55e1d0fc` (`8b056f84` red tests, `45523b0d` fix, `55e1d0fc` Evidence row)
Status: ready-for-review
**Verdict: FAIL — 1 P1 (R11-1), 0 P0.** 1 P2, 2 P3.

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` could not be called; the trace shows no such call from this agent. I followed `skills/code-review/SKILL.md` by hand (scope, severity, confidence gate) and the security review phases 1-3 by hand on the fix round, with the whole change as context. Phase 4 (fixes) not done: the spawn's rule is "change no code".

Probes, in `/tmp/claude-1000/s/257802561314/scratchpad/r11/`, run with `T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s -rA <file>`: `test_r11_probes.py` (15: round 10's probes ported to lift `ImporterSearchGap`, `_defines_tests` and `importer_commands` with `ast`; new unit and end-to-end probes with the fixtures of `test_t423_verify_run.py` / `test_auto_verify.py`, stub `claude` answers SKIP, then `pytest tests` on the commit and the merge gate; a FAILED `test_u_*` / `test_e_hard_rule_*` is a finding) and `test_r11_scan.py` (read-only, this repo). Nothing in the worktree was changed but this file.

### Round 10 findings: status

| Finding | Status at `55e1d0fc` | Check |
|---|---|---|
| R10-1 (P1) | **fixed for its probe**: a found file with a top-level `test…` function or `Test…` class runs alone (`stop_auto_verify.py:799-811`, `:875-877`). Not fixed for the whole class: R11-1 | `test_r10_1_e_python_files_config_fails` PASSES: `record: fail`, `gate: block`; unit → `['python3 -B -m pytest tests/user_tests.py']`. Unparsable file runs (control PASSES); a plain helper still gets no command (control PASSES) |
| R10-2 (P2) | **fixed for `.py` links**: `git ls-tree -r -z <head> -- <test dirs>`, a `120000` entry ending `.py` raises `ImporterSearchGap` (`:833-841`). A folder link is not caught: R11-2 | `test_r10_2_e_symlinked_alias_blocked` PASSES: row `☐ blocked … (importers of the changed test modules not searched (a symlinked .py file in the test folders: git grep cannot read it))`, `gate: block`; a link outside the test dirs does not block (control PASSES) |
| R10-3 (P3) | in the written gap (AC 1, `tracks.md:635`), as decision 28 says | unit probe still `[]` — now the gap |
| R10-4 (P3) | partly fixed: `Checks:`, "New test(s)", "Review scope" updated. Left stale: R11-4 | read |
| Red tests | `8b056f84` on the old hook (`git archive` copy): `-k r10_` → `2 failed, 1 passed, 110 deselected in 4.26s` — matches `Checks:` "2 failed, 1 passed (R10)" | run |

### P0 — Must fix

None.

### P1 — Should fix before merge

**R11-1. A found file that pytest collects but that has no top-level `test…` function or `Test…` class — the usual Django shape, `class UserModelTests(unittest.TestCase)` in a `*_tests.py` file — is still taken for a helper and never run; the hook writes `tests-pass` and the gate allows the merge for a commit whose suite fails.** `.claude/hooks/stop_auto_verify.py:810-811` (`_defines_tests` checks only `tree.body` names starting `test` / `Test`). Confidence 100 (probed end to end).
pytest collects every `unittest.TestCase` subclass whatever its name, and `python_functions` / `python_classes` settings and test functions under an `if`/`try` block are collected too. Probe `test_e_hard_rule_django_testcase_class` (FAILED): base `pytest.ini` `python_files = tests.py test_*.py *_tests.py` (pytest-django's documented setting), `tests/test_base.py` (`helper()` 1, its own test), `tests/user_tests.py` `class UserModelTests(unittest.TestCase)` asserting `helper() == 1`; the branch changes `helper()` to 5 and its own test. Got `('☑ pass', '… tests run by hook (python3 -B -m pytest tests/test_base.py) — pass', 1, 'allow')`; printed `record: tests-pass | pytest tests on the commit: (1, ['FAILED tests/user_tests.py::UserModelTests::test_user - AssertionError: 5 != 1', '1 failed, 1 passed in 0.01s'])`, `gate: allow`. Unit probes, each `importer_commands` → `[]`: `test_u_django_testcase_class_not_named_test`, `test_u_django_tests_py_file` (`tests/app/tests.py`, `class UserCase(unittest.TestCase)`), `test_u_python_functions_config` (`python_functions = check_*`, `def check_user`), `test_u_test_def_inside_if_block`.
Gap reading: owner Q206 chose "Fix: run it if it has tests"; these files have tests. The written gap (AC 1, `tracks.md:635`) names config-loaded plugins, run-time names, files outside the test folders and Unicode spellings; it does not name these, and the R10-1 sentence states only what runs. So this is outside the gap, the same class as R10-1 (P1).
Action (owner's choice): (a) widen `_defines_tests` so it fails closed — for example `ast.walk` the whole tree: any function named `test…`, any class named `Test…` or with a base class, any assignment to a `test…` name counts (a helper that over-matches runs alone and, collecting nothing, ends `blocked` by decision 8, which fails closed); or (b) write "a test file whose tests pytest finds by a `TestCase` base, a `python_functions`/`python_classes` setting or a nested definition" into the gap. A red test from the probe above either way.

### P2 — Recommended

**R11-2. A tracked symlink to a package folder under the test dirs (`tests/alias` → `pkg`, mode `120000`, no `.py` suffix) is not caught by the R10-2 check, and an importer through it is never run.** `:840` (`name.endswith(b".py")`). Confidence 100. Probe `test_e_hard_rule_symlinked_package_dir` (FAILED): base `tests/pkg/__init__.py` `from .test_base import helper`, `tests/pkg/test_base.py`, `tests/test_user.py` `from alias import helper`; the branch changes `tests/pkg/test_base.py`. Got `☑ pass … (python3 -B -m pytest tests/pkg/test_base.py; python3 -B -m pytest tests/pkg) — pass`, `record: tests-pass`, `pytest tests` `FAILED tests/test_user.py::test_user - assert 5 == 1`, `gate: allow`. The search queues `pkg` by its folder name and never sees `alias`. Outside the gap's words (R10-2's clause names only "a symlinked `.py`"). As with R10-2 the link must already be on the default branch. Action: raise `ImporterSearchGap` on any `120000` entry under the test dirs (and, by the same reasoning, a `160000` gitlink, not probed), or write folder links into the gap. This repo has no non-regular entry under the test dirs (`git ls-tree -r -l 55e1d0fc -- tests/ .claude/hooks/tests/`: every mode `100644`/`100755`), so the wider check blocks nothing here.

### P3 — Optional

**R11-3. `_defines_tests` reads the same blob again for every grep that finds the file** (`:875`, no cache by path). Measured cost on this repo is small (below), so optional; a `dict` keyed by path would cap it at one read per file.
**R11-4. Stale text.** Evidence row "Verification command run" still says `110 passed in 87.21s at dbdb2108`; the Demonstration AFTER still says `dbdb2108 → 110 passed`. The fact at `55e1d0fc` is `113 passed` (below). The "Full smoke suite" row's cause text "while another verify run wrote files" is not what the trace shows: the error is `[Errno 17] File exists: '…/test_ac4_start_with_no_usable_1/proj/.claude/hooks/lib'`, on the destination inside the test's own `tmp_path` (see item 4 below).

### Hard rule re-check (item 2 of this review)

Outside the written gaps (decisions 16, 18, 20, 21, 23; Q201 file scope; Q205; Q206), a `tests-pass` row for a commit whose own tests fail is still reachable through R11-1 (a `TestCase` class not named `Test…`; also `python_functions`/`python_classes` settings and nested definitions, unit-probed) and R11-2 (a symlinked package folder), each with an end-to-end probe ending `gate: allow`. Checked and holding: R10-1's probe, R10-2's probe, R9-1 (relative import, `test_ctl_*` in round 10), an unparsable found file runs, `record_confirms_pass` and every reader through it: `git diff --stat a9ca5bb4 55e1d0fc -- .claude/hooks/lib .claude/hooks/pre_bash_block_unsafe_merge.py` is empty, and the merge gate file is not in `210c059a..55e1d0fc`.

### Item 3: the new reads (`git cat-file` + `ast.parse`, `git ls-tree`)

- Can they run anything: no. `git cat-file blob <head>:<path>` has no `--textconv`/`--filters`, so no driver runs; `ast.parse` builds a tree and executes nothing. Both use the same `env` as the grep (`GIT_NO_REPLACE_OBJECTS=1`, `GIT_NO_LAZY_FETCH=1`, `GIT_*_PATHSPECS` dropped), argv lists, no shell.
- Read outside the commit's tree: no. `head` is the commit hash from `vr.head_commit`; `path` has passed `vr.test_path` (`_safe_path`: `[A-Za-z0-9._/-]`, no `/` start, no `.`/`..`/empty part, ≤200 bytes) before `_defines_tests` is called (`:866-867`), so `<head>:<path>` names a blob in that tree. `ls-tree` is limited to `-- tests/ .claude/hooks/tests/`.
- Hang: each call has `timeout=vr.GIT_TIMEOUT_S` (5 s); a `TimeoutExpired`, a `RecursionError`/`MemoryError` from `ast.parse`, or a non-zero exit propagates to `run()`'s `except Exception` → `blocked` (fails closed). `SyntaxError`/`ValueError` → counts as tests (runs).
- Cap on this repo (`test_r11_scan.py` at `55e1d0fc`, each of the 248 `.py` files under the test dirs as the only change): `248 .py files under the test dirs, 242 test_*.py, 0 __init__.py`; `calls by kind: {'ls-tree': 248, 'grep': 1699, 'cat-file': 42}` (one `ls-tree` per run; greps unchanged from round 10); max calls in one run 81 (`.claude/hooks/tests/conftest.py`, `tests/conftest.py`); `max commands: 73 | total commands: 1579` (unchanged: no helper here defines tests); `commands outside the test dirs: []`; `raised: []` (no symlink, none over the cap); `total seconds: 13.1` (10.6 in round 10). Largest `.py` blob under the test dirs: 129681 bytes (`tests/test_auto_verify.py`); `ls-tree` output about 30 KB.

### Item 4: the `test_t372` failure in the Evidence row

A flake, not caused by T423. The saved output of that run gives `shutil.Error: [('…/wt-T423/.claude/hooks/lib', '/tmp/pytest-of-hungnguyenhuu/pytest-221/test_ac4_start_with_no_usable_1/proj/.claude/hooks/lib', "[Errno 17] File exists: …")]` from the fixture `test_auto_verify._project`'s `shutil.copytree(HOOKS, …)` (`tests/test_auto_verify.py:124`): the destination folder already existed inside the test's fresh `tmp_path`, before any hook ran, so no code under review had run in that test yet. With the stub answering PASS the T423 paths in that test are `untracked`/`move_out`/`move_created`, which write only under `<checkout>/.claude/verify-runs/`, never `.claude/hooks/lib`. Reruns alone: `6 passed` five times out of five (1.27-1.30 s); the whole `tests` suite alone: `2914 passed, 1 skipped` (below). The likely cause is a second pytest session sharing `/tmp/pytest-of-<user>` at the same time; not proven.

### Security review (by hand on `a9ca5bb4..55e1d0fc`; Risk High)

- Phase 1 and 2: two new read-only git calls (`cat-file blob`, `ls-tree -r -z`), argv lists, no shell, fixed env, inputs a commit hash and a path checked by `vr.test_path` (item 3). `ImporterSearchGap`'s text in the row is a fixed string, never file content.
- Phase 3: the asset is the `tests-pass` record; it is not forged (same writer and reader). R11-1/R11-2 make the pass's test scope narrower than the importers: a correctness gap of the pass, not injection or data exposure. No secret, network call or new privilege. No HIGH or MEDIUM vulnerability in the skill's sense.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| `git diff --stat a9ca5bb4 55e1d0fc` | the fix round | `stop_auto_verify.py` 40, `test_t423_verify_run.py` 39, `tracks.md` 2, the guide 3, this report 9 (`5 files changed, 81 insertions(+), 12 deletions(-)`) |
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `113 passed in 100.83s (0:01:40)` — matches "New test(s)" (`113 passed`) |
| Red: `-k r10_` on the `8b056f84` copy (old hook) | red | `2 failed, 1 passed, 110 deselected in 4.26s` |
| `python3 -B -m pytest -q -p no:cacheprovider tests` (alone) | pass | `2914 passed, 1 skipped, 6 subtests passed in 200.38s (0:03:20)` |
| `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests` (alone, after) | 1 failed | `1 failed, 7176 passed, 7 skipped, 844 subtests passed in 735.71s (0:12:15)`; the one is `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (live board, AC 7) — matches the Evidence row |
| `python3 -B -m pytest -q -p no:cacheprovider tests/test_t372_start_stamp_run.py` ×5 | pass | `6 passed` each |
| `r11/test_r11_probes.py` | 7 failed, 8 passed | failed: `test_u_django_testcase…`, `test_u_django_tests_py_file`, `test_u_python_functions_config`, `test_u_test_def_inside_if_block`, `test_e_hard_rule_django_testcase_class` (R11-1); `test_u_symlinked_package_dir_alias`, `test_e_hard_rule_symlinked_package_dir` (R11-2); passed: the round 10 re-runs and controls |
| `r11/test_r11_scan.py` (read-only) | inside the cap | see item 3 |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` (inside the template comment under `## Auto decisions`) was taken out for this commit and put back after, uncommitted, as found. The review commit holds only this `## Review round 11` section.

## Review round 12

Agent: reviewer (`qa-expert`, fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..2c7ee7f3` on `feat/t423-verify-run` in `../wt-T423`; the fix round since round 11 is `1af4262b..2c7ee7f3` (`febaedaf` red tests, `c4befb1d` fix, `2c7ee7f3` Evidence row)
Status: ready-for-review
**Verdict: PASS — 0 P0, 0 P1, 0 P2, 3 P3.**

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` were not called; the trace has no such call from this agent. I followed `skills/code-review/SKILL.md` by hand (scope, P0-P3 severity, confidence gate ≥75) and the security review phases 1-3 by hand on the fix round, with the whole change as context. No fixes applied (rule: change no code). An earlier round 12 spawn stopped at the step limit with no record; its probe files in `scratchpad/r12/` were read line by line and re-written into `scratchpad/r12b/` before use, and every result below is from my own runs.

Probes, in `/tmp/claude-1000/s/257802561314/scratchpad/r12b/`: `test_r12b_probes.py` (19; unit probes lift `ImporterSearchGap` and `importer_commands` with `ast`; end-to-end probes use the fixtures of `test_t423_verify_run.py` / `test_auto_verify.py`, stub `claude` answers SKIP, then `pytest tests` on the commit and the merge gate; a FAILED `test_h_*` / `test_r1*_e_*` would be a finding), run as `T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s -rA <file>` → `19 passed in 14.48s`; `test_r12b_flake.py` (item 4).

### Round 11 findings: status

| Finding | Status at `2c7ee7f3` | Check |
|---|---|---|
| R11-1 (P1) | **fixed** as decision 29 says: `_defines_tests` and `import ast` are gone; any other found file runs alone (`stop_auto_verify.py:861-865`), its command goes into `empty_ok`; `run()` drops from `empty_ok` every command `vr.test_run_commands` gave for the changed files (`:1076-1079`); `_run_tests` excuses only `returncode == 5` for a command in `empty_ok` (`:608`) | `test_r11_1_unit_every_shape_now_runs` ×4 (`TestCase` class, `app/tests.py`, `python_functions` name, test under `if`) each get their command; `test_r11_1_e_django_testcase_class`: row `☑ fail … (… python3 -B -m pytest tests/user_tests.py)`, `pytest tests` exit 1, `gate: block` |
| R11-2 (P2) | **fixed**: any `120000` or `160000` entry from `git ls-tree -r -z <head> -- tests/ .claude/hooks/tests/` raises `ImporterSearchGap` (`:819-827`) | `test_r11_2_unit_symlinked_package_dir_raises`, `test_r11_2_unit_submodule_raises` (gitlink via `update-index --cacheinfo 160000`), `test_r10_2_unit_symlinked_alias_raises` PASS; `test_r11_2_e_symlinked_package_dir`: row `☐ blocked … (a symlink or submodule in the test folders: git grep cannot read it)`, `gate: block`; control: a link outside the test dirs does not block |
| R11-3 (P3) | **gone** with the `cat-file` read (`grep -n "ast\.\|cat-file\|_defines_tests"` on the hook: no match) | read |
| R11-4 (P3) | **fixed** for the three lines named: Evidence "Verification command run" `115 passed`, Demonstration AFTER `115 passed`, "Full smoke" row gives the `[Errno 17]` text. Still stale elsewhere: R12-3 | read |
| Gap text | AC 1 (`tasks/TASK_GUIDE_T423.md:61`) and `docs/claude-md/tracks.md:635` now say "any other found file (a helper) runs alone … exit 5 … is not a fail" and "any tracked symlink or submodule … `blocked`", matching Q207 | read |

### Hard rule re-check (item 2 of this review)

No route found, outside the written gaps, to a `tests-pass` row or a gate `allow` for a commit whose own tests fail.
- **Can `empty_ok` cover a file that holds failing tests?** No. pytest exits 5 only when it collects no test and has no error; an explicitly named file is collected whatever its name (`python_files` is skipped for an initial path), so a found file with a failing test exits 1 and a found file that breaks at import exits 2. Probes: `test_h_helper_with_failing_test_any_name_no_config` (default config, helper `checks.py` with a failing `test_user`) → `☑ fail`; `test_h_helper_that_breaks_at_import` → `☑ fail` (`plain_helper.py` exit 2); `test_r11_1_e_django_testcase_class` → `☑ fail`. A test that the project's own config deselects or ignores (`addopts -m/-k`, `collect_ignore`) is not run by the project's suite either, so it is not one of "its own tests".
- **Can a changed file's own run get the allowance?** No. `changed = list(paths)` is taken from `vr.test_run_commands` before the search and removed from `empty_ok`, and `_run_tests` matches whole command strings. `test_h_changed_test_file_emptied_keeps_exit_5_a_fail`: the changed `test_base.py` loses its tests while a helper imports it → `☑ fail (… python3 -B -m pytest tests/test_base.py)`. A changed helper-named file (`user_tests.py` under `python_files`) has the folder (`pytest tests/`) as its own run, which keeps exit 5 a fail; its explicit run found as an importer is in `empty_ok`, but a failure there is exit 1: `test_h_changed_named_test_file_failing_and_found` (new) → `☑ fail (… pytest tests/; … pytest tests/user_tests.py)`, `gate: block`. `test_c_changed_helper_self_reference`: changed-file run `['python3 -B -m pytest tests/']`, the self-found explicit run in `empty_ok`.
- **Only helpers get the allowance**: `test_c_empty_ok_never_holds_a_test_file_conftest_or_package` — a `test_*.py`, a `*_test.py`, a `conftest.py` folder and an `__init__.py` package folder are found, `empty_ok == ['python3 -B -m pytest tests/helper_x.py']`.
- Unchanged by the fix round: `git diff --stat 1af4262b 2c7ee7f3` touches no file under `.claude/hooks/lib/` and not the merge gate; `record_confirms_pass` and its readers are as rounds 1-11 checked.

### Item 3: running every found helper

- **Nothing outside the test dirs runs as a pytest target.** Every command is `python3 -B -m pytest <found>` or its folder, and `found` must pass `vr.test_path` (`[A-Za-z0-9._/-]`, prefix `tests/` or `.claude/hooks/tests/`, no `..`) and end `.py` (`:851-852`), else `ValueError` → `blocked`. A symlink or gitlink in the test dirs now blocks; an untracked or changed file in the checkout blocks (`tree_differs`); so no link can carry a target outside. Argv lists, no shell. What a helper imports when pytest loads it is the same trust as any test the project runs. Probe: every command in the unit probes starts `python3 -B -m pytest tests`.
- **No loop.** `seen` is keyed by module stem, so a cycle (`loop_b` imports itself and `util`; two `util.py` files share one stem) ends: `test_c_helper_cycle_and_same_stem_terminate` → 4 commands. More than 100 stems raise → `blocked`; each git call has the 5 s timeout and all test commands share one deadline.
- New effect (not a defect): a helper's module-level code now runs on its own under pytest, also for a file found only by a word in a comment. It runs inside the run's time limit, and anything it creates is moved out (AC 3).

### Item 4: the `test_t203_ac3_off_still_runs_a_marked_task[start]` flake

Not caused by T423, and T423's diff does not lengthen the window that causes it. Mechanism, measured once on this branch (`test_r12b_flake.py`, 30 runs of the `[stop]` case): the test returns as soon as `_wait_row` sees the row, but the detached `--run` process was **still alive at that moment in 30 of 30 runs** and lived on about 22 ms (`linger s: 0.022`-`0.023`); after the test's project folder was removed (as the teardown does), the detached run **re-created `proj/.claude/hooks/lib/__pycache__/task_context.cpython-314.pyc` in 3 of 30 runs** (`put back: ['proj/.claude', 'proj/.claude/hooks', 'proj/.claude/hooks/lib', …]`). The next test, `[start]`, gets the same truncated tmp folder `test_t203_ac3_off_still_runs_a0` (the stopped spawn's trace data shows `[start]` reusing `…a0` after `[stop]`'s teardown), so its first `mkdir(proj/.claude)` (`tests/test_auto_verify.py:123`) meets `[Errno 17]`. From the code: everything after `write_row` in `run()` is `write_slot` and the close-out; T423's only edits there are the `skipped` text and adding `vr.TESTS_PASS` to the pass set (hunk `@@ -613,11 +1114,11 @@`); the PASS answer in this test never reaches T423's test run. The 4/20 vs 1/20 counts are not a significant difference (two-sided Fisher exact p = 0.342). Round 11's `test_t372` `[Errno 17]` instance fits the same race. A fix belongs to the test harness (wait for the detached run to exit, or run the hook with `-B`), outside T423.

### P0 — Must fix

None.

### P1 — Should fix before merge

None.

### P2 — Recommended

None.

### P3 — Optional

| File | Line | Finding | Confidence | Action |
|---|---|---|---|---|
| `.claude/hooks/stop_auto_verify.py` | 861-865 | **R12-1.** A found helper holding a test that the project's own suite does not collect (default `python_files`, a `checks.py` with a failing `test_user`) makes the hook write `☑ fail` while `pytest tests` exits 0 (`test_h_helper_with_failing_test_any_name_no_config`: `pytest tests` `1 passed`). Fails closed and follows Q207 ("run every found file"), but a `fail` is never retried, so the user's `/verify` is the way out | 90 | owner's awareness only; no change needed by Q207 |
| `.claude/hooks/stop_auto_verify.py` | 857-860 | **R12-2.** R9-1's package-folder run has no exit-5 allowance: a found `__init__.py` whose folder holds no test makes `pytest tests/util` exit 5, so a commit whose tests all pass gets `☑ fail` (`test_c_found_package_folder_with_no_tests_is_a_false_fail`: row `☑ fail (… pytest tests/util)`, `pytest tests` `2 passed`; printed `FALSE FAIL`). Fails closed; Q207's allowance names only "any other found file (a helper)". This repo has no `__init__.py` under the test dirs | 95 | follow-up ticket if wanted (add the package-folder command to `empty_ok`) |
| `tasks/TASK_REVIEW_T423.md` | 79-82, 91 | **R12-3.** Stale lines: `Checks:` still says `113 passed after the round 10 fix`, lists red runs only to R10 (not `febaedaf`'s 3 failed, 2 passed) and "rounds 6-10 FAIL"; the Evidence `verify` row, `Not done:` and `Closed:` lines name the auto verify pass at `8d2c6aba` (the round 5 report commit), not the code now under review | 100 | update the lines; a new auto verify run on the reviewed head is needed before merge (as `Checks:` already says) |

### Security review (by hand on `1af4262b..2c7ee7f3`; Risk High)

- Phase 1 and 2: the fix removes two reads (`git cat-file`, `ast.parse`) and adds no subprocess call; it adds pytest runs of files under the test dirs, as argv lists, no shell, paths checked by `vr.test_path` (item 3). The `ls-tree` refusal widens (any `120000`/`160000`); the row text is a fixed string, never file content.
- Phase 3: the asset is the `tests-pass` record; the exit-5 allowance cannot hide a failing collected test (hard rule section). No secret, network call, data exposure or new privilege. No HIGH or MEDIUM vulnerability.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| `git diff 1af4262b 2c7ee7f3 -- .claude/hooks/stop_auto_verify.py .claude/hooks/lib docs` | the fix round | hook only (`_defines_tests`/`import ast` removed, `empty_ok` added, `ls-tree` check widened) and `tracks.md:635`; nothing under `lib/` |
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `115 passed in 93.24s (0:01:33)` — matches the Evidence row (`115 passed`) |
| `r12b/test_r12b_probes.py` | pass | `19 passed in 14.48s` (hard-rule probes hold; R12-1/R12-2 shown by printed rows) |
| `r12b/test_r12b_flake.py` (one bounded measurement) | measured | `runs 30 | alive when the row was seen 30 | re-created under proj/ 3 | linger s: [0.022, …]` |
| Full suites | not re-run | the disk is nearly full and the fix round touches only the hook's importer search; the Evidence row's full-suite results stand as the implementer's |
| Red run of `febaedaf` on `1af4262b` | not re-run | commit message: `3 failed, 2 passed on 1af4262b` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` (inside the template comment under `## Auto decisions`) was taken out for this commit and put back after, uncommitted, as found. The review commit holds only this `## Review round 12` section.

## Review round 13

Agent: reviewer (`qa-expert`, fresh context; wrote none of the code under review)
Task: T423 — verify run: test-only SKIP verdict, moved-out files, `--retry`
Reviewed: `210c059a..5ab673cf` on `feat/t423-verify-run` in `../wt-T423`; the fix round after the auto verify FAIL at `eb042583` (decision 30) is `eb042583..5ab673cf` (`e38467c9` red tests, `3873858f` fix, `5ab673cf` Evidence rows)
Status: ready-for-review
**Verdict: PASS — 0 P0, 0 P1, 0 P2, 4 P3.**

Skills: this spawn has no `Skill` tool, so `Skill({ skill: "code-review" })` and `Skill({ skill: "security-review" })` were not called; the trace has no such call from this agent. I followed `skills/code-review/SKILL.md` by hand (scope, P0-P3 severity, confidence gate ≥75) and the security review phases 1-3 by hand on the fix round, with the whole change as context. Judged against owner Q208 ("Verify run wins": the before-call move of a stray `/verify` file removes the folders it emptied; R4-2 keeps every other folder from before the call). No code changed.

Probes, in `/tmp/claude-1000/s/257802561314/scratchpad/r13/`: `test_r13_probes.py` (21: 3 unit probes on `remove_emptied_parents` lifted with `ast`; end-to-end probes with the fixtures of `test_t423_verify_run.py` / `test_auto_verify.py`, stub `claude` answers SKIP, then the row, `git status`, the moved files and the merge gate), run as `T423_WT=<worktree> python3 -B -m pytest -p no:cacheprovider -s -rA <file>`. First run `2 failed, 19 passed`: both failures were my probe's own assertion (`git status` must be empty, but the hook's own row write shows ` M tasks/TASK_REVIEW_T951.md`); with the assertion narrowed to no `??` line, the re-run of the scenario and link probes gave `8 passed`; all 21 probes hold.

### Item 1: V-1 and V-2

| Item | Status at `5ab673cf` | Check |
|---|---|---|
| V-1 | **fixed**. `run()` calls `remove_emptied_parents(top, strays)` right after `move_out` (`stop_auto_verify.py:1078-1079`); `folders_before` is now taken after that move (`:1081`), so a folder the stray move removed is not in it | `test_s_stray_file_passes_and_leaves_no_folder[skills/verify/SKILL.md]` and `[.claude/commands/verify.md]`: row `☑ pass … tests run by hook (python3 -B -m pytest tests/test_ok.py) — pass`, `gate: allow`, no `??` line, the parent folder gone, the file under `.created/`, `.claude/hooks/` kept |
| V-2 | **fixed**: `len(sys.argv) != 3 or not sys.argv[2].strip()` (`:128`) | `test_v2_blank_ids` ×6 (`--start`/`--retry` with `''`, `' '`, `'\t'`): exit 2, `usage:` on stderr, the stub `claude` never called |

**What `remove_emptied_parents` (`:883-898`) can remove.** Only an empty folder: it breaks on a link, a non-folder or a non-empty folder, and `os.rmdir` itself refuses a non-empty one. It walks only the parent chain of each stray path git listed (`STRAY` prefixes, `:616`), deepest first, and stops at the first folder that is not empty.
- A tracked folder is never empty while it holds a tracked file; `.claude/` holds `.claude/hooks/`. Probe `test_k_tracked_folder_kept`: tracked `.claude/commands/other.md` kept after the stray `verify.md` moved.
- A user's folder below or beside the stray is kept, and the run fails closed: `test_k_user_folder_under_stray_kept_blocked` (user `skills/verify/keep/` and `keep2/`): both kept, `SKILL.md` moved, row `☐ blocked`, `gate: block`.
- Links: `test_k_stray_that_is_a_link_moves_the_link_only` (`skills/verify` is a link to a folder outside): the link moves, the outside `SKILL.md` is untouched, row `☑ pass`. `test_k_skills_dir_is_a_link_outside_untouched` (`skills` is a link): git lists `skills` alone, nothing is moved, row `☐ blocked (untracked files could change the test run: skills)`, outside `verify/SKILL.md` untouched. Unit `test_u_never_removes_nonempty_or_link`: a leaf link and a non-empty folder stay.
- Outside the checkout: not from `run()`; see R13-1 for the race-only case.

**The post-call snapshot.** Taken after the stray move and before the call, so R4-2 and R7-6 still hold for the after-call move. `test_k_after_call_move_r4_2_r7_6` (a stray before the call; the call creates `skills/verify/SKILL.md` and `made/x.txt`): row `☑ pass`, both `SKILL.md` copies moved (`SKILL.md`, `SKILL.md.1`), `made/` and `skills/` removed. `test_k_after_call_keeps_user_folder` (user's empty `keep/` before the call; the call creates `keep/x.txt`): `keep/x.txt` moved, `keep/` kept, row `☐ blocked (untracked folders could change the test run: keep/)`.

### Item 2: the verify run's own scenarios, end to end

| Verify-run step | Row now | Matches Q208 |
|---|---|---|
| 4: stray `skills/verify/SKILL.md` before the call | `☑ pass`, `gate: allow`, `skills/verify/` and `skills/` gone, file in `.created/` | yes |
| 5: stray `.claude/commands/verify.md` before the call | `☑ pass`, `gate: allow`, `.claude/commands/` gone, file in `.created/` | yes |
| 6: an empty `skills/verify/` alone (no file) | `☐ blocked (untracked folders could change the test run: skills/, skills/verify/)`, `gate: block`, folder kept | yes: the move emptied nothing, so R4-2 keeps it (R13-3) |
| 9: `--retry ''` | exit 2, `usage: stop_auto_verify.py --retry <TASK_ID>` | yes |

### Item 3: hard rule re-check

No route found, outside the written gaps, to a `tests-pass` row or a gate `allow` for a commit whose own tests fail. The fix round removes only empty folders and narrows the argv check. An empty folder holds no `conftest.py`, test or config, and its removal cannot hide a tracked change or an untracked file (`tree_differs` still reads both). `lib/` and the merge gate are unchanged (`git diff --stat eb042583..5ab673cf`: the hook, its test file, `tracks.md`, the guide, this file).
- `test_h_failing_commit_with_stray_is_fail[skills/verify/SKILL.md]` and `[.claude/commands/verify.md]`: `tests/test_bad.py` plus a stray → `☑ fail (the tests run by hook did not all exit 0: python3 -B -m pytest tests/test_bad.py)`, `gate: block`.
- `test_h_stray_conftest_under_stray_folder_cannot_skip`: a skip-all `conftest.py` in the stray folder and another in `tests/` → both stray files moved, the untracked `tests/conftest.py` blocks: `☐ blocked (untracked files could change the test run: tests/conftest.py)`, `gate: block`.

### Item 4: the `test_r4_2` re-pin

Not a weakening beyond Q208. The old test pinned exactly the case Q208 reverses (a folder the stray move emptied is kept). The new test pins a user folder from before the call, kept, and the run `blocked`, which is what Q208 keeps. One coverage gap: R13-2.

### P0 — Must fix

None.

### P1 — Should fix before merge

None.

### P2 — Recommended

None.

### P3 — Optional

| File | Line | Finding | Confidence | Action |
|---|---|---|---|---|
| `.claude/hooks/stop_auto_verify.py` | 883-898, 1078-1079 | **R13-1.** `remove_emptied_parents` walks the parents of every stray git listed, not only those `move_out` moved, and checks only the leaf folder for a link. From `run()` git never lists a `..` path or a path through a link, and `move_out` refuses a link folder, so the file stays and the folder is not empty. Only a race reaches it: another process deletes the stray, or swaps a parent for a link, between `untracked()` (`:1073`) and the move. Then an empty folder the move did not empty is removed, possibly through the link. Unit `test_u_unreachable_inputs_documented` printed `` `..` input: outside folder kept = False | intermediate link: outside/verify kept = False``. Impact: one empty folder | 80 | follow-up if wanted: let `move_out` return the moved paths, and check `_no_link_below(top, full)` before `os.rmdir` |
| `.claude/hooks/tests/test_t423_verify_run.py` | 802-811 | **R13-2.** After the re-pin, no test pins "a folder from before the call that the after-call move empties is kept" (`grep -n "def test_r4_2\|keep"`: only `test_r4_2_a_folder_from_before_the_call_is_kept`, whose `keep/` no move touches). A mutant that runs `remove_emptied_parents` after the call too would pass the suite. The behavior holds today: `test_k_after_call_keeps_user_folder` | 85 | add that probe as a test |
| `.claude/hooks/stop_auto_verify.py` | 1073-1081 | **R13-3.** An empty `skills/verify/` from before the call (left by a hook at `eb042583` or earlier, or made by the user) still ends `blocked`, as Q208 and R4-2 say. The row names the folder, but `git status` does not show an empty folder | 90 | owner awareness; the next auto verify run should expect `blocked` for its step 6 |
| `tests/test_t372_start_stamp_run.py` | — | **R13-4.** The `[Errno 17]` flake (round 12 item 4: a detached run re-creates `proj/.claude/hooks/lib/__pycache__` after teardown) fails more often with T423. Same `git archive` export (tests, `.claude/hooks`, settings, board, `tracks.md`, `.gitignore`), 20 runs of this file each: base `210c059a` 2 runs with a failure; `eb042583` 9; `5ab673cf` 7 (and 4 of 6 earlier). The fix round did not change the rate. In the worktree: 3 of 5. So round 12's "T423's diff does not lengthen the window" does not hold for `test_t372`. The fix belongs to the test harness (wait for the detached run to exit) | 85 | follow-up ticket for the harness; take the Evidence row's `2914 passed` as one lucky run |

### Security review (by hand on `eb042583..5ab673cf`; Risk High)

- Phase 1 and 2: the new code is one `os.rmdir` loop and a stricter argv check. It adds no subprocess call, no shell, no network and no read of file content. The removal is limited to empty folders on the parent chain of git-listed stray paths; links stay (item 1). The log line uses `shown()` on a path, never file content.
- Phase 3: the asset is the `tests-pass` record and the user's files. No file is deleted; only empty folders are removed (R13-1 is a race-only case for one empty folder). The hard rule holds (item 3). No HIGH or MEDIUM vulnerability.

### Evidence (commands run by the reviewer, 2026-12-15)

| Check | Result | Output |
|---|---|---|
| `git diff eb042583..3873858f -- <hook> <tests> tracks.md <guide>` | the fix round | `remove_emptied_parents` added, called after `move_out`; `folders_before` moved after it; argv check; `test_r4_2` re-pin; 2 new parametrized tests; `tracks.md:663-665`; Q208 in the guide |
| Verification command `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t423_verify_run.py` | pass | `119 passed in 95.97s (0:01:35)`, matches the Evidence rows (`119 passed`) |
| `r13/test_r13_probes.py` | pass | 21 probes; see the note above on the first run |
| `python3 -B -m pytest -q -p no:cacheprovider tests` | 1 flake | `1 failed, 2913 passed, 1 skipped, 6 subtests passed in 189.40s`; the failure is `tests/test_t372_start_stamp_run.py::test_ac4_start_with_no_usable_session_id_writes_no_stamp[a/../b]`, `shutil.Error … [Errno 17] File exists: '…/proj/.claude/hooks/lib'` (R13-4); the Evidence row says `2914 passed, 1 skipped` |
| `.claude/hooks/tests` full suite | not re-run before this commit | 12 minutes, and the disk is nearly full; the Evidence row (`1 failed, 7182 passed, 7 skipped`, the live-board test) stands as the implementer's |
| Red run of `e38467c9` on `eb042583` | not re-run | commit message: `4 failed on eb042583` |

Note on this file: the uncommitted hook line `Paused: auto-mode check failed — …` (inside the template comment under `## Auto decisions`) was taken out for this commit and put back after, uncommitted, as found. The review commit holds only this `## Review round 13` section.
