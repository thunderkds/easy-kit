# TASK_REVIEW — T409: Sensitive-path hook: line continuations, brace links, and the long-command ask

> Sibling of `tasks/TASK_GUIDE_T409.md`. Reviewer: fresh-context `qa-expert`, 2026-12-10, commit `ca2ecaeafae6d81aeafff456e3a45715d9a898f8`, diff `main...ca2ecaea` (this is the review of round 3's fix).
> The `Skill` tool was not available to the reviewer: `code-review` and `security-review` were done by hand (diff read, differential probes of `main`'s hook against the branch hook, mutations of the branch hook).

---

## Verdict

**PASS.** AC 1-7 hold with real output. No P0, P1 or P2 finding. The one P2 of the earlier round (a `#` in a quoted word stops the join) is fixed and pinned. 174 + 31 command shapes were probed against `main`: 0 shapes asked on `main` and are silent on the branch. Six P3 notes remain; none blocks the merge.

## Findings

| # | Sev | Where | Finding | Suggested action |
|---|-----|-------|---------|------------------|
| P3-1 | P3 | `_folder_arguments`, `mv` branch (carried over) | `mv x {config,plain}` and `mv -t gone config` are silent on `main` and on the branch. bash expands the first to `mv x config plain`: `config` is a source. The brace code expands the sources, but `mv` drops the last word as the destination first; `-t` is not read (T378). | Out of AC scope; list for T378 or a follow-up. |
| P3-2 | P3 | `join_continuations` + `shell_data._read_heredoc` | An **unquoted** heredoc whose body holds a backslash is not stripped (`shell_data.py`: "joins a line ending in a backslash"), so `cat <<EOF` newline `rm -r \` newline `config` newline `EOF` now asks (silent on `main`). A false ask, never a silent pass. The Edge Case row "a continuation inside a heredoc body is not joined (bodies are stripped first)" holds for a quoted tag (`<<'EOF'`, silent) and for a body with no backslash, not for this shape. | Accept. Or word the row as "a quoted heredoc". |
| P3-3 | P3 | `folder_hits`, comment lines; reset `None` | Round 3 removed the comment guard on purpose: `rm -r plain # note \` newline `config` and `rm -r plain # \` newline `config` now ask (silent on `main`). bash runs `config` as its own command there, so these are false asks, the price named in the code comment. No test row pins the trade (a later "fix" back to a comment guard would re-open P2-1 only for the five round 3 shapes, which are pinned). Also: dropping the `wheres = [cwd]` reset between the readings (mutation M6) keeps all 13 tests green; it can only add asks. | Accept. Optional: one row `rm -r plain # note \` newline `config` asks. |
| P3-4 | P3 | AC 6 text (carried over) | AC 6 ("a `\` newline inside single quotes is not joined") holds behind a data command (`echo`, span stripped). `rm -r 'conf\` newline `ig'` (bash: a file named `conf\<newline>ig`) is joined to `config` and asks; silent on `main`. A false ask. | Accept, or word AC 6 "behind a data command". |
| P3-5 | P3 | `memory/MEMORY.md:29` | The T397 line still ends `T409 open`. The Supervisor owns memory writes; `memory/decisions.md` carries the Supervisor's uncommitted edit (not read as part of this commit). | Supervisor: update on merge. |
| P3-6 | P3 | `_gate`, naming of predicted paths | With D1 = A, a long command whose predicted path is named plainly now also lists that path when another hit asks ("a predicted path is named too"). Intended by D1; recorded so the owner knows it is by design. | None. |

Round 3 items from the earlier review, re-checked: **P2-1 fixed** (`rm -r "a #b" \` newline `config`, `rm -r 'a #b' \`, `rm -r a\ #b \`, `mv "x #" \` newline `config gone`, `find "x #y" \` newline `config -delete`: silent on `main`, ask on the branch; row `test_ac2_a_quoted_hash_before_a_continuation_does_not_stop_the_join`). **P3-2 fixed** (the cost bound is pinned: with `unread = False` the test `test_ac4_the_ask_names_the_predicted_path_over_the_limit` fails on `'is not read a second time' not found`). **P3-3 of the earlier round is moot** (the guard it tested is gone; see P3-3 above).

Cut list check (guide `## Approach`): the other `SEGMENT_BOUNDARY_PATTERN` users (`blank_spaced_spans`, `unexpanded_globs`, `only_reads`) were checked in round 2, one probe each: none reads a command as read-only because of a continuation; no fix needed. `lib/shell_data.py` is not in the diff.

## Acceptance Criteria

| AC | Result | Evidence |
|----|--------|----------|
| 1 `mv \` newline `config gone` asks, names the path | pass | `test_ac1_a_continued_move_names_the_folder` (asserts `.env` in the reason); probe: `main` silent, branch ask |
| 2 `rm -r \`, `find \` newline ask | pass, including a `#` before the continuation | `test_ac2_*` (5 tests); probe: main silent, branch ask for `rm -r \`, `find \`, `rm \ -r \`, `git checkout -- \`, `find . -path \ ...`, a continuation inside a word, `sudo`/`nice`/`timeout` before the verb, `cd plain && rm -r \ ../config`, `echo $(rm -r \ config)` |
| 3 `rm -rf {lkreal,fine}` asks | pass | `test_ac3_*`; main silent, branch ask; also `{fine,lkreal}`, `{a,{lkreal,b}}`, `{lk*,fine}`, `lk{real,x}`, `{config,plain}`, `find {config,plain} -delete`, `git checkout -- {config,plain}`, `mv {config,plain} gone`; quoted or escaped braces (`"{q,x}"`) still ask |
| 4 (D1 = A) long command names the predicted path in ask and `[admin]` log; cost bound kept | pass | `test_ac4_*` (ask text, `[admin]` log `paths`, and a silent row for a long command with only the predicted file); ask text and times below |
| 5 `echo a \` newline `b`, `mv \` newline `plain other` silent | pass | `test_ac5_*`; silent on both hooks |
| 6 `echo 'x\` newline `y'; rm -r plain` silent | pass (data command only, P3-4) | `test_ac6_*` |
| 7 timing tests pass | pass | verification command below; probe times equal (below) |

Edge Case Checklist: CRLF (`rm -r \` CR LF `config`: silent on both, as in bash; row present); two continuations (`rm \ -r \ config` asks); `\\` newline (silent, row present; 3 backslashes joins and asks, 4 does not); heredoc body (P3-2); each new test fails on `main` (below); header text updated (`pre_tool_sensitive_path.py` lines 89-93); `memory/MEMORY.md` stale (P3-5).

## Security review (by hand; Risk High)

- **Loosening check.** `folder_hits` reads the split text (as `main`) and then the joined text; `segments` is a superset of `main`'s. `walked` and the budget are shared, so the second reading cannot silence a hit the first found; a budget that runs out counts as a hit (T363 AC 4). `wheres` is reset between the readings, so no `cd` state leaks (without the reset the second reading only adds folders). The brace code keeps the word as written (`[a] + expansion`), so a quoted or escaped brace folder is still walked. In `_gate` the change only adds paths to `unpredicted` when `unread` is true; `exempt` holds no protected pattern, so `admin_must_ask` and the guard's controls are unchanged. A non-string `command` raises and asks (caught by the outer `except`). No loosening found.
- **Differential probe (this commit).** 174 shapes (`/tmp/claude-1000/s/977600493618/scratchpad/probe4/corpus.py`: comments and quoted `#`, odd and even backslash runs, continuation before verb, flag, folder, in a word, in quotes, with `;` `&&` `||` `|`, `cd`, `$()`, backtick, subshell, wrappers, CRLF, heredocs, escaped-quote confusers, braces: plain, nested, glob, quoted, escaped, 1,200 entries, `{,}`) and 31 more (`corpus_b.py`, `corpus_c.py`: control-flow and heredoc variants with and without a continuation): **0 shapes asked on `main` and silent on the branch.** 80 shapes are branch-only asks; each one was checked against bash: all are real removals of the folder, or an accepted false ask (P3-2, P3-3, P3-4).
- **Silent on both (not regressions):** `echo a | xargs rm -r \` newline `config` and `xargs rm -r config` (also silent without the continuation), `{ rm -r config; }`, `if true; then rm -r config; fi`, `for ... do rm -r config; done`, `case ... esac` (the verb is `{`, `then`, `do`; also silent without a continuation; T378), `bash -c`, `eval`, `rm -r $(echo \` newline `config)`, `git clean -fdx config`, `git rm -r config`, `cp -r`, `rsync --delete`, `mv x {config,plain}`, `mv -t` (P3-1). All the same on `main`.
- **Cost / DoS.** No quadratic pattern: `CONTINUED_LINE_PATTERN` is anchored by a lookbehind and `\Z`. Times in the table below equal `main` within noise, including 20,000 backslashes on one line, 5,000 distinct folder arguments continued, 5,000 brace words and a 500-step `cd` chain.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t409_sensitive_gaps.py` (13 tests, AC 1-6; AC 7 by the two older timing suites). Run with `main`'s hook (`/tmp/claude-1000/s/977600493618/scratchpad/timing/hooks/pre_main.py`, lib identical, test file of this commit): `Ran 13 tests ... FAILED (failures=13)` (13 failure records, 6 test methods: `test_ac1_*`, `test_ac2_a_quoted_hash_*` (5 subtests), `test_ac2_rm_and_find_*` (3), `test_ac3_a_brace_list_*` (2), both `test_ac4_*`). |
| Verification command run | ☑ pass | `python3 -m pytest .claude/hooks/tests/test_t397_sensitive_gaps.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t409_sensitive_gaps.py -q -p no:cacheprovider` → `66 passed, 119 subtests passed in 23.29s` |
| Negative cases hold | ☑ pass | Mutations of the branch hook, `test_t409_sensitive_gaps.py` run each time: `unread = False` (cost bound lost) → 1 failed (`'is not read a second time' not found`); `unread = True and ...` → 1 failed (the silent long-command row); odd-run pattern replaced by `\\\Z` → 1 failed (`mv \\` newline `config gone` asks); join reading dropped (`if False:`) → failures in AC 1 and the quoted-hash rows; brace expansion dropped → 2 failed (AC 3); split reading dropped (join only) → failures in the comment rows; predicted path not named when unread → 2 failed (ask text and `[admin]` log); no `wheres` reset → 0 failed (P3-3, adds asks only). Probe: `rm -r \` newline `config`, `mv \` newline `config gone`, `rm -rf {lkreal,fine}`, `mv \` newline `plain other`, `echo a \` newline `b`: main silent/silent/silent/silent/silent, branch ask/ask/ask/silent/silent. |
| verify | ☑ pass | auto-run by hook, session 8eb42055-710e-4fb7-86d1-9adf5d48da52, commit 39eeec42a8473829224ece2a87f795bd414303ec, log .claude/verify-runs/T409-39eeec42a847.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed: `folder_hits`, `join_continuations`, `CONTINUED_LINE_PATTERN`, the `_gate` block, the header text, the new test file, and the heredoc stripper (`shell_data._read_heredoc`, read only, for P3-2). Not reviewed: the sensitive pattern list, approvals, board code (out of scope in the guide). `lib/shell_data.py` is not in the diff. `PROJECT_KANBAN.md` change is the board row move only. |
| Full smoke suite still green (no regression) | ☑ pass (3 failures, none from this change) | `python3 -m pytest .claude/hooks/tests -q -p no:cacheprovider` → `3 failed, 6823 passed, 7 skipped, 704 subtests passed in 449.52s`. The 3: `test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]` (AGENTS.md is not in the diff) and `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (board state) are the 2 known on `main`; `test_step_limit_agent_scope.py::test_ac4_a_single_looping_agent_is_still_blocked_resets_and_escalates` failed under load (other sessions ran pytest at the same time) and passes alone: `python3 -m pytest .claude/hooks/tests/test_step_limit_agent_scope.py -q -p no:cacheprovider` → `7 passed in 15.67s`. The `tests/` folder: `python3 -m pytest -q -p no:cacheprovider --deselect tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` → `2886 passed, 1 deselected, 6 subtests passed in 189.03s`. The deselected test fails on any branch that edits a hook; it passes again once the branch is merged. |
| **Companion score (easy-verifier)** | ☑ N/A | not run by the reviewer |
| **UI: Visual regression** | ☑ N/A | no UI component |
| **UI: Design-system compliance** | ☑ N/A | no UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI component |

Timing, hook run as a process, project dir with a few files, median of 3, `main` then branch:

```
  4249 chars  long 4.2k with .env + predicted: main 0.10s (ask) | branch 0.10s (ask)
105049 chars  long 105k same: main 1.23s (ask) | branch 1.26s (ask)
 38901 chars  5000 distinct folder args, continued: main 0.82s (silent) | branch 0.67s (silent)
 28901 chars  5000 distinct folder args, one line: main 0.26s (silent) | branch 0.24s (silent)
 67785 chars  5000 brace words: main 0.54s (silent) | branch 0.61s (silent)
 40895 chars  3000 continued rm lines: main 0.61s (silent) | branch 0.63s (silent)
 20013 chars  20000 backslash line: main 0.07s (silent) | branch 0.07s (silent)
  6007 chars  cd chain continued: main 0.12s (ask) | branch 0.17s (ask)
```

AC 4 ask text on the branch (task predicts `infra/main.tf`; command `echo y > .env; tee infra/main.tf:evil; <4,200 chars of git -c options>`; `main` names `.env` only):

```
branch: ... touches a sensitive path: .env (pattern `.env`), infra/main.tf (pattern `infra/**`). Listed in .claude/sensitive-paths.txt and the active task T314 does not list it under '## Files to Change (Predicted)'; a predicted path is named too: a command over 4000 characters is not read a second time.
```

---

## Demonstration

**BEFORE** (`main`'s hook, probe project with `config/.env` listed, 2026-12-10): `mv \` newline `config gone` → silent; `rm -r \` newline `config` → silent; `find \` newline `config -delete` → silent; `rm -r "a #b" \` newline `config` → silent; `rm -rf {lkreal,fine}` → silent; long command with a vetoed predicted path → ask names `.env` only.

**AFTER** (branch hook, same project): the first five → `permissionDecision: ask`; the long command → ask names `.env` and `infra/main.tf`.

**DELTA**: a `\` line continuation before a folder (a quoted `#` earlier on the line included), a link inside `{a,b}`, and a vetoed predicted path in a long command no longer slip past the sensitive-path ask.

**WITNESS**: qa-expert reviewer in a fresh context, 2026-12-10, probe scripts in the reviewer scratchpad (`/tmp/claude-1000/s/977600493618/scratchpad/probe4/`), not the implementing agent.

## Review history

- Round 1 (`ade03fa6`): a `\` ending a comment line is no continuation. Fixed in `ade03fa6`.
- Round 2 (`c69029bb`, security review): quote-stripper misreads of a comment (`echo \" #" \`) and quoted or escaped braces (`"{q,x}"`). Fixed: the text is read split and joined, both count; the brace word is walked as written and as each expansion.
- Review of `011666c9`: PASS with one P2 (a `#` in a quoted word or after `\ ` stops the join; silent on `main` too) and P3s on the unpinned cost bound, the unpinned comment guard, AC 6 wording. All three actions taken in `ca2ecaea`: the comment guard is gone (every continued line is joined), the cost bound is pinned by the ask text.
- This review (`ca2ecaea`): PASS, no P0-P2.

## Auto decisions

Mode: auto

1. `\`+CRLF is not a line continuation (the hook follows Linux bash; `rm -r \`+CRLF+`config` stays silent, pinned by `test_ac2_an_escaped_backslash_or_a_crlf_still_ends_the_segment`); the Cygwin/MSYS `igncr` case is an accepted limit in `memory/decisions.md` — DEBATED: A, keep bash's reading (Advocate 1: A, plus a header note on `igncr`; Advocate 2: A, plus a must-ask test; Advocate 3: A, no code change) ⚠ decided for you — please review
2. D1 = A for the long-command ask (keep `MAX_SECOND_READING`, name the predicted paths unread) — RULE: `tasks/TASK_GUIDE_T409.md` § Decision for the owner ("D1 resolved = A (owner, 2026-12-10)")
3. Security review round 2 found 2 silent regressions (`echo \" #" \`+newline+`rm -rf dir`; `rm -rf "{q,x}"`); fixed so `folder_hits` reads split and joined text and counts both, and walks a brace word as written plus its expansions — RULE: `.claude/hooks/pre_tool_sensitive_path.py:18` "Fail toward the human, never a silent allow"
4. Removed the comment guard (review round 3 P2-1: `rm -r "a #b" \`+newline+`config` was silent); the price is a rare extra ask on `cmd # note \`+newline+`<folder>` — RULE: `.claude/hooks/pre_tool_sensitive_path.py:18` "Fail toward the human, never a silent allow"
5. `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` fails on this branch (it fails on every branch that edits `.claude/hooks`, passes on `main`); not changed here — RULE: `AGENTS.md:98` "Scope locking: Touch only code required by the task"
6. P3 left as recorded limits: `mv x {config,plain}` (brace after the mv target; silent on `main` too) and keyword prefixes — RULE: `tasks/TASK_GUIDE_T409.md` § Out of scope ("New shell spellings beyond the ones named here (T378 owns the wider shell-spelling list)")

Checks: round-1 reviewer stopped on a merge-gate refusal of its probe command (`[hook:pre_bash] Auto-mode gate — cannot push/merge: … the command may run git push, merge or pull in a hidden form`; the command held no push or merge); it was not rerun in another form, and later reviewers got a ready copy of `main`'s hook so their probes needed no `git` word; verification command 66 passed; `.claude/hooks/tests` 2 failed (both fail on clean `main`), rest passed; `tests/` 1 failed (T356 branch pin, decision 5); timing 4,249 chars 0.116 s on `main` and branch; reviewer rounds 1-4 (round 1 blocked by a gate; round 2 stopped by the Supervisor when round 3 code landed; round 3 PASS with one P2, fixed; round 4 PASS on `ca2ecaea`, no P0-P2); Supervisor `code-review` and `security-review` Skill runs; auto-checked, not /verify
Memory: `memory/decisions.md` — new entry "2026-12-10 — T409: the sensitive-path hook reads past a line continuation…", T397 entry "Follow-up: T409" marked fixed; `memory/MEMORY.md` index line after the merge (a MEMORY.md edit after the reviewed commit would void the review)
Not done: merge (yours); auto verify: ☑ pass (session 8eb42055-710e-4fb7-86d1-9adf5d48da52, commit 39eeec42a8473829224ece2a87f795bd414303ec, log .claude/verify-runs/T409-39eeec42a847.log); `memory/MEMORY.md` index line for the T409 decisions entry after the merge; `[ticket]` log lines from this session's own probe commands (scratch folders under the scratchpad, `config/.env`, `real/secrets/x`, `.env`): logged to `sensitive-admin-6e8ec876-….jsonl`, not task work
Closed: row moved to Done 2026-12-10 — auto verify pass (session 8eb42055-710e-4fb7-86d1-9adf5d48da52, commit 39eeec42a8473829224ece2a87f795bd414303ec); Gates 5 and 6 checked
