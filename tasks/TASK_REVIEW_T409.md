# TASK_REVIEW — T409: Sensitive-path hook: line continuations, brace links, and the long-command ask

> Sibling of `tasks/TASK_GUIDE_T409.md`. Reviewer: fresh-context `qa-expert`, 2026-12-10, commit `011666c9c2a7e0f608419de4f80eebefc4930c8d`, diff `main...011666c9`.
> The `Skill` tool was not available to the reviewer: `code-review` and `security-review` were done by hand (diff read, then differential probes of `main`'s hook against the branch hook).

---

## Verdict

**PASS with one P2 follow-up.** AC 1-7 hold with real output. No command shape that asked on `main` is silent on the branch (131 + 47 probed shapes, 0 regressions). One guard gap in the same class as AC 2 is left open (P2-1); the owner decides: fix now or record as a limit.

## Findings

| # | Sev | Where | Finding | Suggested action |
|---|-----|-------|---------|------------------|
| P2-1 | P2 | `join_continuations` / `COMMENT_START_PATTERN`, `.claude/hooks/pre_tool_sensitive_path.py:~270, ~948` | **A `#` inside a quoted word or after `\ ` stops the join, so the continuation still hides the folder.** The comment test runs on text where a non-data command keeps its quotes, so `#` in `"a #b"` reads as a comment start. The line is not joined, `joined == text`, and no second reading runs. Silent on `main` and on the branch (not a regression): `rm -r "a #b" \` newline `config`, `rm -r 'a #b' \` newline `config`, `rm -r a\ #b \` newline `config`, `mv "x #" \` newline `config gone`, `find "x #y" \` newline `config -delete`. bash joins all five and removes `config`. The same line with `echo` in front asks (the data span is stripped). This is AC 2's class with a harmless-looking `#` in front. | Fix: when a line holds a `#` that is not proven a comment, count the joined reading as well (more asks only, same rule as round 2). Price: `rm -r plain # note \` newline `config` then asks (a false ask, see P3-3). Or write it in `memory/decisions.md` as a limit. |
| P3-1 | P3 | `_folder_arguments`, `mv` branch | `mv x {config,plain}` is silent on `main` and on the branch. bash expands it to `mv x config plain`: `config` is a source. The new brace code expands the sources, but `mv` drops the last path word as the destination before the expansion. Same for `mv -t gone config` (`-t` is not read; pre-existing, T378). | Out of AC scope; list for T378 or a follow-up. |
| P3-2 | P3 | `test_t409_sensitive_gaps.py` AC 4 | **The cost bound is not pinned.** With `unread = False and ...` (mutation: the long command is read a second time again) all 12 tests still pass. D1 = A says "keep the cost bound"; no test fails if it is lost. Measured times are equal (below), so the bound costs nothing now, but a later edit can drop it unseen. | Add a test that patches `predicted_only_as_whole_words` to raise on a command over 4000 characters with another hit. |
| P3-3 | P3 | `join_continuations` comment guard | The comment guard has no discriminating test. With the guard removed (mutation) all 12 tests pass, yet `rm -r plain # note \` newline `config` then asks (false ask; silent now). The round 1 test only checks shapes the split reading already asks about. | Add `rm -r plain # note \` newline `config` to the silent rows of AC 5. |
| P3-4 | P3 | `join_continuations`, AC 6 text | AC 6 ("a `\` newline inside single quotes is not joined") holds only for a data command (`echo`, where the span is stripped). `rm -r 'conf\` newline `ig'` (bash: a file named `conf\<newline>ig`) is joined to `config` and asks; silent on `main`. A false ask, never a silent pass; contrived. | Accept; or word AC 6 as "behind a data command". |
| P3-5 | P3 | `_gate`, naming of predicted paths | With D1 = A, a long command whose predicted path is named plainly (`tee infra/main.tf`, no veto) now also lists the predicted path in the ask when another hit asks. The text says "a predicted path is named too". Intended by D1 ("naming one more path can only make the ask more complete"); recorded so the owner knows it is by design. | None. |

Cut list check (guide `## Approach`): the other `SEGMENT_BOUNDARY_PATTERN` users (`blank_spaced_spans` line 549, `unexpanded_globs` line 635, `only_reads` line 1087) were checked, one probe each. `only_reads`: `find config \` newline `-delete`, `sort \` newline `-o f`, `cat x \` newline `> y` all give "not read-only" (verb `-delete`/`-o` is not a reader, or the `[<>]` test fires), so `[admin]` never reads them as reads. The other two only mask globs and messages. No fix needed; none made.

## Acceptance Criteria

| AC | Result | Evidence |
|----|--------|----------|
| 1 `mv \` newline `config gone` asks, names the path | pass | `test_ac1_a_continued_move_names_the_folder`; probe: main silent, branch ask |
| 2 `rm -r \`, `find \` newline ask | pass for the shapes named; **P2-1 for a `#` before the continuation** | `test_ac2_*`; probe: main silent, branch ask for `rm -r \`, `find \`, `rm \ -r \`, `git checkout -- \`, `find . \ -path ... -delete`, a continuation inside a word (`conf\` newline `ig`) |
| 3 `rm -rf {lkreal,fine}` asks | pass | `test_ac3_*`; main silent, branch ask; also `{fine,lkreal}`, nested `{a,{lkreal,b}}`, `{lk*,fine}`, `find {config,plain} -delete`, `git checkout -- {config,plain}`; quoted or escaped braces still ask |
| 4 (D1 = A) long command names the predicted path in ask and `[admin]` log | pass | `test_ac4_*` (ask and log); probe: main names `.env` only, branch names `.env` and `infra/main.tf` (output below). The cost bound is unpinned: P3-2 |
| 5 `echo a \` newline `b`, `mv \` newline `plain other` silent | pass | `test_ac5_*`; silent on both hooks |
| 6 `echo 'x\` newline `y'; rm -r plain` silent | pass (data command only, P3-4) | `test_ac6_*` |
| 7 timing tests pass | pass | verification command below; probe times equal (below) |

Edge Case Checklist: CRLF (not a continuation, as in bash: silent on `main` and branch, test row present); two continuations (`rm \ -r \ config` asks); heredoc body not joined (`cat <<EOF` / `foo \` / `EOF` / `rm -r config` asks, no change); `\\` newline (silent, test row present); each new test fails on `main` (below); header text updated (line 89-93); `memory/decisions.md` T397 entry says "fixed 2026-12-10" in the Supervisor's uncommitted edit (not read as part of this commit).

## Security review (by hand; Risk High)

- **Loosening check.** `folder_hits` reads the command split (as `main`) and then joined; `segments` is a superset of `main`'s, `walked` and the budget are shared, `wheres` is reset between the readings. The brace code keeps the word as written (`[a] + expansion`). So the folder reading can only add asks. A budget that runs out counts as a hit (T363 AC 4), so the second reading cannot silence anything. In `_gate` the change only adds paths to `unpredicted` when `unread` is true; `exempt` holds no protected pattern, so `admin_must_ask` and the guard's controls are unchanged. No loosening found.
- **Differential probe.** 131 shapes (continuations before verb, flag, folder, in a word, with `;` `&&` `||`, comments, heredocs, escaped backslash, CRLF, `$'..'`, wrappers `sudo env time xargs`, braces, nested braces, globs inside braces, `cd` plus brace) and 47 more (comment, brace, `git` and `mv` variants): 0 shapes asked on `main` and silent on the branch. 
- **Remaining silent shapes** (all silent on `main` too): P2-1, P3-1, `bash -c 'rm -r config'`, `rm -r \` newline `$(echo config)`, `git clean -fdx config`, `git rm -r config` (not in `GIT_FOLDER_SUBCOMMANDS`, by design).
- **Cost / DoS.** No pattern is quadratic: `CONTINUED_LINE_PATTERN` is anchored by a lookbehind. 100,000 backslashes, 40,000 continuations (160 KB), 40,000 newlines, 20,000 braces: times equal to `main` (see below). A brace group that expands past `MAX_BRACE_EXPANSIONS` raises and asks (as the token reader already does).

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t409_sensitive_gaps.py` (AC 1-6; AC 7 by the two older timing suites). Red run against `main`'s hook (copy of `.claude/hooks` with `main`'s `pre_tool_sensitive_path.py`, lib identical): `8 failed, 9 passed, 21 subtests passed`; the failing ones are `test_ac1_*`, `test_ac2_rm_and_find_*` (3 subtests), `test_ac3_a_brace_list_*` (2 subtests), both `test_ac4_*`. |
| Verification command run | ☑ pass | `python3 -m pytest .claude/hooks/tests/test_t397_sensitive_gaps.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t409_sensitive_gaps.py -q` → `65 passed, 114 subtests passed in 13.02s` (second run: `65 passed, 114 subtests passed in 22.80s`) |
| Negative cases hold | ☑ pass | Mutations of the branch hook, test file run each time (`.claude/hooks/tests/test_t409_sensitive_gaps.py`): odd-run pattern replaced by `\\\Z` → `1 failed`; join reading only (split reading dropped) → `4 failed`; brace word as written dropped → `17 failed`; **comment guard removed → 12 passed (P3-3)**; **`unread = False` → 12 passed (P3-2)**. Probe: `rm -r \` newline `config`, `mv \` newline `config gone`, `rm -rf {lkreal,fine}`, `mv \` newline `plain other`, `echo a \` newline `b`: main silent/silent/silent/silent/silent, branch ask/ask/ask/silent/silent. |
| verify | ☐ N/A | left for the auto verify hook |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed: `folder_hits`, `join_continuations`, the `_gate` block, header text, the new test file, and the other `SEGMENT_BOUNDARY_PATTERN` users (`blank_spaced_spans`, `unexpanded_globs`, `only_reads`). Not reviewed: the sensitive pattern list, approvals, board code (out of scope in the guide). `lib/shell_data.py` unchanged (diffed against `main`). `PROJECT_KANBAN.md` change is the board row move only. |
| Full smoke suite still green (no regression) | ☑ pass (2 failures not from this change, the 2 known on `main`) | `python3 -m pytest .claude/hooks/tests -q -p no:cacheprovider` → `2 failed, 6823 passed, 7 skipped, 699 subtests passed in 433.20s`; the 2 failures: `test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]` (AGENTS.md is not in the diff) and `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` ("T378 owns a row under 'In Progress' ... resolved it to 'None'", board state; the reviewer did not run them on `main`, the guide names 2 known failures there). `python3 -m pytest -q -p no:cacheprovider --deselect tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` (the `tests/` folder) → `2886 passed, 1 deselected, 6 subtests passed in 209.06s`. The deselected test fails on any branch that edits a hook (`git diff --name-only <merge-base> -- .claude/hooks` is non-empty: `pre_tool_sensitive_path.py`, `test_t409_sensitive_gaps.py`); it passes again once the branch is merged. | |
| **Companion score (easy-verifier)** | ☑ N/A | not run by the reviewer |
| **UI: Visual regression** | ☑ N/A | no UI component |
| **UI: Design-system compliance** | ☑ N/A | no UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI component |

Timing, 4000+ character command with `.env` and a vetoed predicted path (hook run as a process, project dir with 9 files; `main` then branch, seconds): 4,352 chars 0.09 / 0.09; 21,148 chars 0.21 / 0.21; 105,584 chars 0.82 / 0.81; 422,257 chars 3.22 / 3.19. Other long shapes (main / branch): 160,012 chars of continuations 3.33 / 3.34; 280,011 chars of newlines 2.33 / 2.33; 120,007 chars of braces 1.57 / 1.59; 100,005 backslashes 0.13 / 0.12. No slowdown.

AC 4 ask text, `main` then branch (task T901 predicts `infra/main.tf`; command `echo y > .env; tee infra/main.tf:evil; <4,200 chars of git -c options>`):

```
main:   ... touches a sensitive path: .env (pattern `.env`). Listed in .claude/sensitive-paths.txt and the active task T901 does not list it under '## Files to Change (Predicted)'.
branch: ... touches a sensitive path: .env (pattern `.env`), infra/main.tf (pattern `infra/**`). Listed in .claude/sensitive-paths.txt and the active task T901 does not list it under '## Files to Change (Predicted)'; a predicted path is named too: a command over 4000 characters is not read a second time.
```

P2-1 probe, `main` then branch (both silent): `'rm -r "a #b" \\\nconfig'`, `"rm -r 'a #b' \\\nconfig"`, `'rm -r a\\ #b \\\nconfig'`, `'mv "x #" \\\nconfig gone'`, `'find "x #y" \\\nconfig -delete'` → `main=silent branch=silent`.

---

## Demonstration

**BEFORE** (`main`'s hook, probe project with `config/.env` listed, 2026-12-10): `mv \` newline `config gone` → silent; `rm -r \` newline `config` → silent; `find \` newline `config -delete` → silent; `rm -rf {lkreal,fine}` → silent; long command with a vetoed predicted path → ask names `.env` only.

**AFTER** (branch hook, same project): the first four → `permissionDecision: ask`; the long command → ask names `.env` and `infra/main.tf`.

**DELTA**: a `\` line continuation before a folder, a link inside `{a,b}`, and a vetoed predicted path in a long command no longer slip past the sensitive-path ask.

**WITNESS**: qa-expert reviewer in a fresh context, 2026-12-10, probe scripts in the reviewer scratchpad (`/tmp/claude-1000/s/977600493618/scratchpad/probe/`), not the implementing agent.

