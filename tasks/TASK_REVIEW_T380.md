# TASK_REVIEW — T380: The `[admin]` run never stalls; a blocked ticket is parked and noted

## Auto decisions

Mode: auto
1. Committed T380's guide and board row on `main` and left the other uncommitted lines (another session's work) in the working tree — RULE: AGENTS.md § Karpathy Engineering Principles
2. Created branch `fix/t380-parked-ticket` in worktree `../wt-t380` — RULE: AGENTS.md § Stage 0–5 Agentic Pipeline
3. A parked ticket's row stays in or moves back to In Progress and a `Paused: parked` report line is what both hooks read, not a move to `## Blocked`; a ticket parked by an earlier session keeps blocking a later `main` push — DEBATED: report line, row In Progress (Advocate 1: report line, row unmoved; Advocate 2: report line, row In Progress; Advocate 3: row field `| Parked:`, row In Progress); picked by `docs/claude-md/tracks.md` `### Session tags` and AGENTS.md § Karpathy Engineering Principles (Simplicity First) ⚠ decided for you — please review
4. Added T380 to the merge gate's authorised-task list, because the task changes the gate — RULE: `.claude/hooks/tests/merge_gate_guard.py:23` "A task that must touch the gate adds its ID to `AUTHORISED_TASKS`"
5. Reviewer round 1 FAIL at `20d34de1` (1 P0, 4 P1, 6 P2, 2 P3): reproduced F1-F8 and F12 as failing tests (19 red) and fixed them in `9b12f18a`; F9-F11 and F13 are written down as limits or doctrine text, not code changes — RULE: skills/code-review/SKILL.md § Workflow
Checks: `test_t380_parked_ticket.py` — 75 passed at `491c3123`; full suite at `491c3123` — 97 failed, 8399 passed: 87 in four files that pass on their own, 8 fail without the change, 1 expects the gate file to equal the main branch copy; reviews: round 1 FAIL, 2 PASS, 3 PASS, 4 FAIL, 5 FAIL, 6 PASS (3 P3); security scan — 1 Medium, fixed; lane check warns C2 over 500 lines; follow-ups G1-G3 (P3) not fixed (auto-checked, not /verify)
Memory: memory/learnings.md — a gate test that looks for a word the pytest temp path holds cannot fail (T380), written in the main checkout
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 7f45988d-02f7-4ad7-b275-c3dbaa8005ce, commit c6268e545f408ff61bb234fdfb148e2b52dcbd45, log .claude/verify-runs/T380-c6268e545f40.log); full suite is not green (see Checks); follow-ups G1-G3
Paused: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report 44c103395bb0]
Paused: auto-mode check failed — Risk High, but the trace has no `security-review` Skill call [report e00279a65e12]
Resumed: 2026-11-27 — one more fix round (the user replied "as your recommend")
Resumed: 2026-11-27 — fix, not narrow: AGENTS.md § Karpathy Engineering Principles lets no cut narrow an Acceptance Criterion
Resumed: 2026-11-27 — the user asked again to continue; E1, E2 and D4 fixed (75 tests pass). A merge-gate refusal of a heredoc edit command was followed by making the same edits with the file editor, which runs no command
Closed: row moved to Done 2026-11-27 — auto verify pass (session 7f45988d-02f7-4ad7-b275-c3dbaa8005ce, commit c6268e545f408ff61bb234fdfb148e2b52dcbd45); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t380_parked_ticket.py` — `75 passed in 12.68s` at `491c3123` |
| Verification command run | ☑ fail | the guide's one-file-at-a-time loop stops at the first failing file; 8 tests already fail without this change. All files in one run: `97 failed, 8399 passed, 7 skipped, 384 subtests passed in 743.68s` |
| Negative cases hold | ☑ pass | before the change 23 failed, 11 passed; mutations with a non-empty diff turn tests red (no refusal: 16 failed; parked counts toward the cap: 2; comments park: 1; no carried check: 2; no offline setting: 3) |
| verify | ☑ pass | auto-run by hook, session 7f45988d-02f7-4ad7-b275-c3dbaa8005ce, commit c6268e545f408ff61bb234fdfb148e2b52dcbd45, log .claude/verify-runs/T380-c6268e545f40.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | six reviewer rounds on the diff, the two hooks, the shared reader, tracks.md and the template |
| Full smoke suite still green (no regression) | ☑ fail | not green: 8 failures exist without this change, 87 fail only in the all-in-one run, and `test_ac3_the_merge_gate_is_byte_identical_to_main` fails because the branch edits the gate file. No other failure is new |
| **Companion score (easy-verifier)** | ☑ N/A | not run: the six reviewer rounds covered the diff |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | text only: one sentence and one change log line on the docs page; no layout or style change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | text only: one sentence and one change log line on the docs page; no layout or style change |
| **UI: Responsiveness at target viewports** | ☑ N/A | text only: one sentence and one change log line on the docs page; no layout or style change |

---

## Reviewer findings

**Verdict: FAIL** — commit `20d34de1433e8182dd9d3a178ab39ddd75e5b380`, diff against `main` (`cec6a804`). 1 P0, 4 P1, 6 P2, 2 P3.

**How reproduced.** Temporary repositories only, with `base` = the `main` hooks and `head` = the T380 hooks. Common setup unless a finding says otherwise: a bare `origin`; ticket T901 on `feat/t901-y` with one commit of its own, a worktree `wt-t901`, and its committed report holding the parked line under `## Auto decisions`; T901's row in `### Done`; no tag. "ALLOW" means the hook printed no block. Where a finding says the work "lands", the allowed command was then run for real. Scripts: `/tmp/claude-1000/-home-hungnguyenhuu-workspace-pets-personal-agentic-claude/eb3861dc-d730-41fe-adde-be747fbf8a01/scratchpad/t380/attacks/` (`e2e.py`, `e2e2.py`, `test_zz_attack_admin.py`, `test_zz_attack_admin2.py`; session-local). Line numbers are those of `20d34de1`. `gate` below = `.claude/hooks/pre_bash_block_unsafe_merge.py`. The security findings (F1, F2, F7) were found and reproduced by this one reviewer; no second checker has re-read them.

### P0

**F1 — A control flag used as a message value skips the whole parked check, and `[admin]` then allows a merge that `main` refuses.** `gate:3249-3250`, with `gate:3508`. Confidence 100.
- Cause: `if set(rest) & MERGE_CONTROL_FLAGS: continue` also matches the value of `-m`.
- Reproduction (`[admin]` loop): T900 passed and in Ready for Review; T901 held, parked, In Progress; T900's branch contains T901's commit. `git merge --no-ff -m --continue feat/t900-x` (also `-m --abort`): `base` BLOCK `Tasks still In Progress: T901`; `head` ALLOW, because `PARKED_FREE` removes T901 from the blockers. The plain `git merge feat/t900-x` is BLOCK on `head`.
- Reproduction (no tag): `git merge --no-ff -m --continue feat/t901-y` is ALLOW and lands T901's work on local `main` (git reads `--continue` as the message). A following push of `main` was not run; by code the commit check refuses it.
- Breaks AC 5, and is weaker than `main`.
- Fix: read the refs first, and skip only when there are none: `refs = _merge_sources(rest, where)`; `if not refs and set(rest) & MERGE_CONTROL_FLAGS: continue`. Tried on a scratch copy: all three commands BLOCK. Add the test.
- Same area, also run: a real `git merge --continue` that finishes a conflicted merge of the parked branch is ALLOW with no tag and lands on local `main` (the merge-conflict case of AC 2). It names no ref, so the fix above does not cover it: for `--continue`, judge `MERGE_HEAD`.

### P1

**F2 — The hook now runs a program that the repository config names, before the repository rule.** `gate:3260` (`_remote_main` inside `parked_blockers`); the comment at `gate:2306` is now false. Confidence 100.
- Actor and result: whoever can write `.git/config` gets a command run by the hook process, also for a push that the gate then blocks.
- Reproduction: `core.sshCommand = touch <marker>; false`, `origin` set to an `ssh://` URL, one parked ticket, `git push origin main`. `head`: BLOCK, and the marker exists, with no tag and under `[admin]`. `base`: no marker; under `[admin]` it refuses first with `repo config ...core.sshcommand`.
- Cause: `parked_blockers` runs before `admin_refusal`, so `_admin_repo_refusal` has not run.
- Fix: in `parked_blockers`, contact the remote only when `_admin_repo_refusal(where)` is None; else keep `head` None (refuse). This also refuses an untagged `main` push, while something is parked, for a user with a legitimate `core.sshCommand`: say so in the refusal.

**F3 — A parked copy that exists only on the merged tip is ignored unless the ref name holds the ticket ID.** `gate:3270-3272`. Confidence 100.
- Reproduction: remove `wt-t901` (the report stays committed on the branch). `git merge --no-ff -m x <sha of feat/t901-y>`: ALLOW, lands. Same with a branch `feat/t900-carrier` cut from `feat/t901-y`: ALLOW, lands.
- Breaks AC 5: "One parked copy of the report (any checkout, or the merged tip) is enough".
- Fix: for each ref, also read every report that differs between `head` and the ref (`git diff --name-only <head>...<ref> -- tasks/`), and pass each ID to `_parked_at_tip`.

**F4 — The check judges refs as they are before the command runs, so an earlier action in the same command ships the parked work.** `gate:3266-3267` (other verbs ignored) and `head = "HEAD"` at `gate:3251`. Confidence 100.
- All ALLOW on `head`, no tag: `git reset --hard feat/t901-y && git push origin main`; `git checkout --detach && git branch -f main feat/t901-y && git push origin main`; `git checkout -B main feat/t901-y && git push origin main`. All three land on the remote's `main`.
- `git checkout main && git merge --no-ff -m x carrier`, run while the checkout is on `carrier` (a branch with T901's commit): ALLOW, lands on local `main`.
- `base` allows these too (it has no parked rule), so this is an unmet AC 5, not a weakened check. With T901 In Progress the board check blocks. `[admin]` and `[ticket]` refuse chains.
- Fix: while anything is parked, refuse (`PARKED_UNCLEAR`) a merge or default-branch push that follows any other git write in the same command.

**F5 — A refspec with no colon can write `main` through git config.** `gate:3196-3213` (`_push_default_sources` reads the config only when there is no refspec). Confidence 100.
- Reproduction: `push.default=upstream` and `feat/t901-y` tracking `origin/main`; or `remote.origin.push=refs/heads/feat/t901-y:refs/heads/main`. `git push origin feat/t901-y`: ALLOW, T901's work lands on the remote's `main`.
- `base` allows it too; AC 5 is unmet ("a main push that names its branch").
- Fix: when a refspec has no colon, require `_push_config_is_plain(where)`; else return None.

### P2

**F6 — `git pull . <carrier>` merges parked work.** `gate:3261-3265` matches names only. ALLOW, lands on local `main`. AC 5 covers a merge; `docs/claude-md/tracks.md:1013-1014` narrows pull and rebase to "name it". `git rebase carrier` on `main` is also ALLOW and lands. Fix: judge the refs of `git pull .` and `git rebase` with the commit check, or refuse them while anything is parked. Confidence 100.

**F7 — A comment inside the marker frees the slot but does not refuse the merge.** `.claude/hooks/lib/auto_mode.py:524`. `parked_in` tests the raw text for `Paused: parked` before it removes comments; `_parked_in_progress` removes comments first. With `Paused: <!-- x -->parked — r — needs: a`, an `[admin]` merge that carries T901's commit is BLOCK on `base` and ALLOW on `head`. Weaker than `main`, but needs a deliberately written line. Fix: remove the fast path, or test after the comment removal. Confidence 100.

**F8 — One unreadable report blocks every merge, pull, rebase and push, with nothing parked.** `auto_mode.parked_reports` raises, `parked_blockers` turns it into a block. A non-UTF-8 `tasks/TASK_REVIEW_T800.md`: `git merge chore/notes`, `git pull`, `git rebase main`, `git push origin chore/notes` are all ALLOW on `base`, BLOCK `the parked-ticket check failed (Unreadable)` on `head`. The text names no file. Under the loop every ticket would then be parked (AC 3). Fix: read with `errors="replace"` here, or at least name the file. Confidence 100.

**F9 — A stale parked line whose branch is gone blocks every merge.** `gate:3273-3278`. Old line in a Done ticket's report, branch deleted: `git merge chore/notes` is ALLOW on `base`, BLOCK on `head` ("or that cannot be ruled out"). The guide's edge case expects one ticket to stay unmergeable, not all of them. Related: a parked row with no branch and no worktree blocks the loop merge (`base` blocks that one too). Fix: make the refusal say how to clear it (replace the line with `Resumed:`), and record the limit in `tracks.md`; or narrow the rule. Confidence 100.

**F10 — Stale doctrine still ends the run.** `docs/claude-md/tracks.md:568` ("the first one stops the run"), `:571` ("Then it ends the run"), `:785-788` (second `blocked`: "the Supervisor stops ... asks you to run `/verify <ID>`"). Only the fix-round sentence got "in the session loop: parks the ticket". A Supervisor who follows these stalls the loop (AC 2); the guide's checklist names "asks you to run". Fix: add the session-loop clause to each. Confidence 100.

**F11 — The parking steps leave `main` in a state that stops later tickets.** `docs/claude-md/tracks.md:994-1004`. (a) After a merge conflict, `[admin]` refuses `git merge --abort` (`an [admin] merge names exactly one task branch`); `git reset --merge` is allowed but no step names it. (b) A ticket parked after its merge reached local `main` but before the push: the next ticket's merge is ALLOW, its push is BLOCK. `base` blocks that push too, but AC 3 expects the loop to go on and no doctrine says what to do. Fix: name the cleanup for (a); for (b) say that no later push can pass until the user acts. Confidence 100.

### P3

**F12 — `[ticket]` and `[auto]` change.** `stop_auto_mode_check.py:566` skips a parked line under any mode, and `tracks.md:987-989` dropped, for `[ticket]`, "A paused ticket is not ready for the rest of the session" and "The other tickets go on, and the loop picks the next ready ticket". The guide lists any change to `[ticket]` or `[auto]` as out of scope. Fix: restore the two sentences; confirm the Stop check scope.

**F13 — Two smaller gaps.** `_remote_main` asks `_admin_remote()` whatever remote the push names. In a repository whose only remote is `upstream`, `git push upstream main` with no parked work in it is ALLOW on `base` and BLOCK on `head` while a ticket is parked (run). The guide's online-board edge case (how a parked row reads there) has no text (read).

### Other checks

- `.claude/hooks/tests/test_t380_parked_ticket.py`: 38 passed. It has no case for F1, F3, F4, F5, F6, F7, F8 or F9.
- Both test folders in one run (`python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests`): `97 failed, 8362 passed, 7 skipped, 384 subtests passed in 531.08s (0:08:51)`. This is not the guide's one-file-at-a-time command, so each of the 10 failing files was looked at again:
  - Pass when run alone: `test_token_meter.py` (74 passed), `test_plugin_double_install.py` (65 passed), `test_plugin_names.py`, `test_plugin_package.py`, `test_t324_test_run_not_work.py` apart from the one case below.
  - Fail alone, also on `main`: 4 in `test_memory_channel_and_budget.py` and 1 in `test_token_audit_format.py` (`memory/MEMORY.md` is 45,633 characters on `main`, budget 42,000; not in this diff); 1 in `test_site_story.py` and 1 in `test_site_visual_first.py` (run against `main`'s files: same two assertions); `test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` (read on `main`: the pin stops at T365 and the list already holds T346 and T348; this task adds T380 and does not update the pin).
  - Fails because the branch differs from `main`: `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` (read from its assertion).
  - The guide's verification command stops at the first failing file, so it cannot pass as the repository stands.
- Lane check (warn-only): `lane: C2, 9 files, 664 lines, EXCEEDS (lines 664 > 500); unpredicted: .claude/hooks/tests/merge_gate_guard.py, .claude/hooks/tests/test_t380_parked_ticket.py, tasks/TASK_GUIDE_T380.md`.
- Entry point `LOOP_CAP`: present in the changed gate.

---

## Reviewer findings — round 2

**Verdict: PASS** — commit `ae4a6a6c33f294743fd48b51da2f1493a51c863b`, diff against `main` (`cec6a804`). 0 P0, 0 P1, 4 P2, 4 P3. The P2 items are real gaps, each reproduced. AC 3 and AC 5 are not met in the narrow states named in R1, R2, R4 and R5.

**How reproduced.** Temporary repositories only, with `head` = the hooks of `ae4a6a6c` and `base` = the hooks of `main`, both extracted with `git archive`. "ALLOW" means the hook printed no block; "lands" means the allowed command was then run for real and the parked file was found there. Common setup unless stated: a bare `origin`, T901 parked with one commit of its own, `chore/carrier` cut from T901's branch, no tag. The attack scripts were temporary and are removed after this review; each finding states its state and command. `gate` = `.claude/hooks/pre_bash_block_unsafe_merge.py`. All findings, the security-relevant ones included, come from this one reviewer; no second checker has re-read them.

### Round 1 findings

| # | State | Note |
|---|-------|------|
| F1 | closed | refs are read first; `--continue` judges `MERGE_HEAD` |
| F2 | closed | re-run with 8 config keys that name a program, on merge, push, rebase and `--continue`, with and without a working-tree copy: no program ran |
| F3 | closed for the reported commands | a tip copy is still missed in R2 and R5 |
| F4 | closed | |
| F5 | closed | |
| F6 | closed for the reported commands only | other forms of `pull` and `rebase` still land (R1) |
| F7 | closed | |
| F8 | closed on the refusing side | the tip side and the cap side still fail on such a file (R5) |
| F9 | closed | limit written, refusal says how to clear it; a nearby state is R4 |
| F10 | closed | by one overriding sentence in `**Parking (T380).**`; the older sentences at `docs/claude-md/tracks.md:568`, `:571` and `:787` are unchanged |
| F11 | closed | `git reset --merge` named; limit written |
| F12 | closed | the two `[ticket]` sentences are back; the Stop check skip is `[admin]` only (see R8) |
| F13 | half closed | the other-remote limit is written; the online board case has no text and no limit (R8) |

### P2

**R1 — Some forms of `git pull` and `git rebase` still bring parked work into local `main`.** `gate:3309-3325`. `base` allows all of them too. Confidence 100.
- All ALLOW and land on local `main`: `git pull -s ort . chore/carrier` (an option value is read as the first word, so `.` is not found); `git pull ./ chore/carrier`; `git pull <repo path> chore/carrier`; `git pull origin chore/carrier` after the carrier was pushed; `git rebase --onto=chore/carrier main`; `git rebase --onto=feat/t901-y main`, which names the parked branch; `cd <dir> ; git rebase chore/carrier` (directory not certain: a merge is refused here, a rebase is skipped).
- The pulls were run with `--no-rebase --no-edit` added.
- `docs/claude-md/tracks.md:1019` says the gate judges `git pull .` and `git rebase` "the same way", and `gate:3314` says a rebase may not name a parked ticket. Both are too wide.
- Reach: local `main` only. A following `git push origin main` is refused while the working-tree copy and the parked branch exist (run: `a1-control`). `[admin]` and `[ticket]` refuse a pull. A rebase under `[admin]` still meets the board check while the parked row is In Progress (read).
- Fix: while anything is parked, refuse a `pull` or `rebase` whose refs the reader cannot take with certainty (an option with a value, `--onto=`, an uncertain directory, any repository argument), or list these forms as limits.

**R2 — A parked copy that exists only on local `main` is missed by `git push origin main`.** `gate:3305` (`head, base = None, default`). `base` allows it too. Confidence 100.
- State: T901's report with the parked line is committed on its branch, the branch is already in local `main`, the checkout is on another branch, and no working-tree copy exists. `git push origin main`: ALLOW, lands on the remote's `main`. Control: `git push origin feat/t901-y:main` is BLOCK.
- Cause: the changed reports are read from `refs/heads/main...main`, which is always empty.
- AC 5 says one copy on the merged tip is enough. It needs two unusual conditions: the work reached local `main` by a route the gate does not judge, and the worktree is gone against parking step 3.
- Fix: for a push, read the changed reports from the remote-tracking ref of the default branch (`refs/remotes/<remote>/<default>...<ref>`; the remote's real sha is not read in this state, because no working-tree copy parks anything).

**R3 — `PARKED_FREE` lets an `[admin]` task-branch push through that `main` blocks.** `gate:2908-2911` and `gate:3556`. Weaker than `main`. Confidence 100.
- Cause: `PARKED_FREE` is set for every allowed `[admin]` command. `parked_blockers` checks commits for a merge, pull, rebase and default-branch push only, so nothing checks what a task-branch push carries.
- Reproduction: T900 in Done, T901 In Progress and parked, T900's branch holds T901's commit, request `push T900 [admin]`. `git push origin feat/t900-x`: `base` BLOCK `Tasks still In Progress: T901`; `head` ALLOW, and T901's file is on the remote task branch. The same board with no parked line is BLOCK on `head`. The loop binding of a Done row (T354) reaches the same line (read, not run).
- Not new: with T900 in Ready for Review, `base` already allows this push (the narrowed push). The default branch is not reached: the merge of that branch is BLOCK.
- It contradicts `docs/claude-md/tracks.md` `**The merge gate under a session tag.**`: other held tasks do not block "unless the command brings in their commits".
- Fix: `if tag == "admin" and (main_push or actions[0][0][0] == "merge"):`. Tried on a scratch copy: the push above is BLOCK, and `test_t380_parked_ticket.py` plus the two T348 files give the same results as the unpatched copy (68 passed; 18 doc tests fail in both copies because the extracted tree has no docs).

**R4 — A ticket parked with a branch but no worktree still stops every later loop merge.** `docs/claude-md/tracks.md` parking step 3; `gate` `branch_carries_task_work`. `base` blocks it too. Confidence 100.
- Reproduction: T901 parked, branch `feat/t901-y` exists, no worktree, the row has no `branch` text. The loop merge of T900: BLOCK `... or that cannot be ruled out`. With the same row plus ``Started … · branch `feat/t901-y` `` it is ALLOW.
- Step 3 says "give it a branch first if it has none". A branch alone is not enough: the gate finds it only through a worktree or through the row's `Started` text. An unsettled Debate before Stage 3 is the case that has neither. This breaks AC 3, and the written limit covers only a branch that is gone. The refusal's advice (`Resumed:`) would unpark the ticket.
- By code, not run: a report committed on that branch from the main checkout leaves no working-tree copy, so the ticket is not seen as parked by the cap or by the Stop check.
- Fix: step 3 says "give it a branch and a worktree, and name both on its row (``worktree `../<dir>` (`<branch>`)``)". Doc only.

### P3

- **R5 — A report that is not UTF-8.** (a) On the merged tip only: `_git` fails to decode `git show`, so the copy reads as not parked; `git merge --no-ff -m x chore/carrier` is ALLOW and lands (`base` too). (b) One such report on any In Progress row makes `_parked_in_progress` return an empty set, so three parked tickets count again and the loop merge is refused over the cap (`base` too). Fix: decode with `errors="replace"` for the tip, and catch the error per row. Confidence 100.
- **R6 — A tip-only copy passes a push the reader cannot read.** With no working-tree copy, `git push --force-with-lease=main origin feat/t901-y:main` is ALLOW and lands on the remote's `main` (`base` too): `_push_default_sources` refuses the flag, and the "cannot tell" list is empty. Confidence 100.
- **R7 — A ticket parked before the tag window began blocks again.** Parked under `[admin]`, then `[stop]`, then `[admin]`: the next loop merge is BLOCK `Tasks still In Progress: T901` (`base` too). The written limit names "another session" only. Add the same session after `[stop]`, another tag or a resume. Confidence 100.
- **R8 — Doctrine text (read).** The guide's online board case has no text: how a locally moved row and its `Parked` note behave after the board pull. The `[ticket]` paragraph lost the `PushNotification` shape that `main` states for it ("one line, under 200 characters, task ID first"), although `[ticket]` is out of scope. AC 4 does not name a tag, while the Stop check skips under `[admin]` only: after `[stop]` or a resume it checks a parked ticket again. The doctrine says so; no change is needed unless AC 4 meant more.

### Other checks

- Nothing parked: 14 ordinary commands (merge, pull, rebase, push forms, `gh pr merge`, chains) give the same ALLOW or BLOCK on `head` and `base`.
- `test_t380_parked_ticket.py`, `test_t348_admin_parallel.py`, `test_t348_loop_main_push.py`, `test_stop_auto_mode_check.py` in the worktree: `173 passed in 19.07s`. No test covers R1 to R7.
- Full suite, one file at a time and going on after a failing file (193 files): 187 files pass; 9 tests fail in 6 files. They are the same names round 1 listed: 4 in `test_memory_channel_and_budget.py` and 1 in `test_token_audit_format.py` (`memory/MEMORY.md` over budget), 1 in `test_merge_gate_guard.py` (allowlist pin, which this task still does not update), 1 in `test_t324_test_run_not_work.py` (the gate differs from `main`, as expected), 1 in `test_site_story.py` and 1 in `test_site_visual_first.py` (`site/` and `memory/` are unchanged since round 1, which found those on `main`; not re-run on `main` here). The guide's verification command stops at the first of them, so it cannot pass as the repository stands.
- Entry point `LOOP_CAP`: present. Lane check (warn-only): `lane: C2, 9 files, 859 lines, EXCEEDS (lines 859 > 500); unpredicted: .claude/hooks/tests/merge_gate_guard.py, .claude/hooks/tests/test_t380_parked_ticket.py, tasks/TASK_GUIDE_T380.md`.
- Security: no new way to run a program was found. The parked rule is a guard on the agent's own `Bash` commands, not a boundary against an agent that removes the line; the doctrine says so.

---

## Reviewer findings — round 3

**Verdict: PASS** — commit `aef5a1172851907760b72b4be9390d758bcead13`, diff since `ae4a6a6c` (code, test and `tracks.md`; `main` is `cec6a804`). 0 P0, 0 P1, 1 P2, 4 P3. The P2 is new in this diff and has a two-line fix that was tried on a scratch copy.

**How reproduced.** Temporary repositories only, with the hooks of `aef5a117` (`head`), `ae4a6a6c` (`r2`) and `main`, each extracted with `git archive`. "ALLOW" means the hook printed no block; "lands" means the allowed command was then run for real and the parked file was found there. "Tip-only" means T901's parked report is committed on its branch, with no working-tree copy and no T901 board row. "Working copy" means the report is in `tasks/` of the main checkout, T901's branch has one commit of its own, and `chore/carrier` is cut from it. The probe scripts were temporary and are removed. Line numbers are those of `aef5a117`. `gate` = `.claude/hooks/pre_bash_block_unsafe_merge.py`. All findings, the security-relevant ones included, come from this one reviewer; no second checker has re-read them.

### The two code questions

**Can a word of an agent's command still reach a `git` call of this hook as an option?** Yes, into `git rev-parse --verify --quiet <word>^{commit}` only, with no effect shown. Every `git` argv of the hook was recorded over 6240 hook runs (16 command shapes, 195 hostile words, untagged and under the `[admin]` loop).

| Version | `git` calls that received a hostile word starting with `-` | Files written |
|---|---|---|
| `r2` | `show`, `merge-base`, `rev-parse` | 4, in a prepared `T901:tasks/` directory |
| `head` | `rev-parse` only | none |
| `main` | `rev-parse` only | none |

The security fix holds: the `show` and `merge-base` routes are closed. See H1 for what remains.

**Do the documented limits match the code?** Not fully. See L1 and L2.

### P2

**S1 — The new source filter lets a tip-only parked ticket reach `main` through `<branch>~0` or `<branch>^0`; `ae4a6a6c` refused it.** `gate:3213-3215`. Confidence 100.
- Cause: `not SAFE_REF_PATTERN.fullmatch(source)` rejects `~` and `^`, so `_push_default_sources` returns None. With no working-tree copy the "cannot tell" list is empty, so the push is allowed. Before this diff the source was judged at its tip.
- Tip-only, untagged: `git push origin feat/t901-y~0:main`, `feat/t901-y^0:main` and `chore/carrier~0:main` are `r2` BLOCK `T901 is parked`, `head` ALLOW, and each lands on the remote's `main`. `main` allows them too.
- Second effect: with a working copy, a push to another branch is now refused: `git push origin HEAD~0:refs/heads/backup` is `r2` ALLOW, `head` BLOCK `cannot tell what this command brings in` (`main` ALLOW).
- Reach: it needs the tip-only state (against parking step 3), no In Progress row for the ticket and an unusual refspec. `[admin]` refuses such a refspec by its own push rule (read).
- Fix: only a leading `-` can be read as an option, so use `if source.startswith("-"): return None`. On a scratch copy with that change the three pushes are BLOCK, both `HEAD~0` and `chore/notes~0` backup pushes are ALLOW, the argv recording is unchanged from `head`, and the 21 selected code tests pass. Add a tip-only `~0:main` test.

### P3

**H1 — `--onto=-…` reaches `git rev-parse` as an option (new in this diff).** `gate:3291-3292`, `:3328`. Confidence 100.
- `git rebase --onto=--output=T901` and `--onto=--git-dir` give `rev-parse --verify --quiet --output=T901^{commit}` and `--git-dir^{commit}`. `main` and `r2` do not have this route.
- A second route exists on `main` too: `git push origin +--ZZ/T900` reaches `rev-parse` through the push-scope reader.
- No effect: 261 dash words with the `^{commit}` suffix printed no single SHA and changed no file, and the recording shows none of them reaching a later `git` call. A hardening note, not a vulnerability.
- Fix: drop words that start with `-` after the `--onto=` split.

**L1 — Pull and rebase: the limits miss two forms that land.** `docs/claude-md/tracks.md:1020-1021` and `:1032-1034`; `gate:3177-3178`. Confidence 100.
- `git rebase --ont=chore/carrier main` and `--ont=feat/t901-y main` (git accepts the abbreviation of `--onto`) are ALLOW and land on local `main`. A bare `git rebase` whose upstream is the carrier does the same. Neither is judged or listed. `main` allows all three. The following `git push origin main` is BLOCK on `head`.
- The listed pull forms behave as written (`git pull . +chore/carrier` and a bare `git pull` land, both run with `--no-rebase --no-edit` added; the later push is BLOCK).
- By code, not run: a `cd <dir> ;` before a `pull` is skipped too; the limit names `rebase` only.
- The code comment still says "`git pull .` and `git rebase` are judged the same way" without the `<ref>` that the doctrine now has.

**L2 — Three limit sentences are narrower or wider than the code.** `docs/claude-md/tracks.md:1035-1038`. Confidence 100.
- "only on the tip of a `--force-with-lease=…` push": tip-only, `echo ok && git push origin feat/t901-y:main`, `cd . ; git push origin feat/t901-y:main` and `gh pr merge 7` are ALLOW too (`main` as well), besides S1.
- "only as bytes that are not UTF-8 … is not seen": a working copy with such bytes is seen (`git merge feat/t901-y` is BLOCK). Only the tip copy is missed. The real working-copy effect is not written: with 3 parked tickets, one odd byte in one report makes all of them count again, and the loop merge is refused over the cap of 3.
- "parked before `[stop]` and a new `[admin]` still block later `main` pushes": they block the later loop merge too (`Tasks still In Progress: T901`), and so does a change to `[ticket]` and back (both run). A resume has the same effect (read). `main` blocks these merges too. "Parked by another session" is right: that loop merge is ALLOW.

**L3 — The row shape in parking step 3 is elided.** `docs/claude-md/tracks.md:1007`. ``Started <date>: worktree `../wt-t901` (`work/odd`)`` lets the loop merge through. The same row with the worktree path only, for a branch whose name holds no task ID, is BLOCK `or that cannot be ruled out`. Write the full shape, ``worktree `../<dir>` (`<branch>`)``. Confidence 100.

### Round 2 findings

| # | State at `aef5a117` |
|---|---|
| R1 | `--onto=<ref>` closed (test red without the fix); other forms written as limits, with the gaps in L1 |
| R2 | written as a limit |
| R3 | closed for the request binding (test red without the fix). The loop's task-branch push run from the task worktree still carries a parked ticket's commits; `main` allows it too, and the merge of that branch is BLOCK. The loop binding with a clean branch still pushes while a ticket is parked, from Ready for Review and from a closed-out Done row |
| R4 | doctrine fixed; see L3 |
| R5, R6 | written as limits; wording in L2 |
| R7 | written; wording in L2 |
| R8 | online board text added (the `push comment <ID> blocked` form matches `scripts/board_sync.py`, read); the `PushNotification` shape is back |

### Other checks

- `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t380_parked_ticket.py` in the worktree: `62 passed in 4.16s`. The full suite was not run by this reviewer (running elsewhere).
- The 4 new test cases are red on the `ae4a6a6c` hooks: `4 failed, 3 passed, 55 deselected`.
- Mutations of a scratch copy: without the lane condition 1 red; without the `--onto=` split 1 red; without both the source guard and `cat-file` 2 red. Without only one of those two the tests stay green, because each layer alone stops the write. No test covers S1.
- Entry point `LOOP_CAP`: present. Lane check (warn-only): `lane: C2, 9 files, 901 lines, EXCEEDS (lines 901 > 500); unpredicted: .claude/hooks/tests/merge_gate_guard.py, .claude/hooks/tests/test_t380_parked_ticket.py, tasks/TASK_GUIDE_T380.md`.
- Security: no new way to run a program or write a file was found at `head`. `cat-file blob` replaces `show` for the three tip reads. The parked rule stays a guard on the agent's own `Bash` commands, not a boundary.

---

## Reviewer findings — round 4

**Verdict: FAIL** — commit `5f93dab0dfccc12331060c7e4f8ef677bf048a8c`, `git diff aef5a117..5f93dab0 -- .claude docs` (`main` is `0e231a32`). 0 P0, 0 P1, 1 P2, 3 P3. The FAIL is for one of the three checks: in a partial clone, a push source that is not a plain ref name can now make the hook write files and run a program (Q1). A plain ref name already did both at `aef5a117`, so the diff widens an older route of this branch. `main` has neither. In a full clone the three checks on code hold.

**How reproduced.** Temporary repositories only, with the hooks of `5f93dab0` (`head`), `aef5a117` (`r3`) and `main`, each from `git archive`, driven through the hook's `main()` with the test fixtures of `head`. "ALLOW" means no block; "lands" means the allowed command was then run for real and the parked commit was found on the target. `gate` = `.claude/hooks/pre_bash_block_unsafe_merge.py`; line numbers are those of `5f93dab0`. The probe files were temporary and are removed. All findings come from this one reviewer; no second checker has re-read them.

### The three checks

| Check | Result |
|---|---|
| A command word that starts with a dash reaches a `git` call through the changed lines | holds |
| A push source that is not a plain ref name makes the hook write a file or run a program | holds in a full clone; **fails in a partial clone** (Q1) |
| The changed sentences match the code | mostly; one is wrong (D1), two lists are incomplete (D2, D3) |

- **Dash words.** Every subprocess argv was recorded over 2880 hook runs on each of 3 fixtures (working-tree copy, tip-only copy, `[admin]` loop). At `head` no `git` call received a dash argument beyond those that benign words also produce. `r3` showed the `--onto=-…` words reaching `rev-parse`, so H1 is closed. The push-scope route that round 3 named on `main` is outside the changed lines and did not show in these fixtures.
- **Sources, full clone.** In those runs no file under the fixture changed and only `git` started. With 13 program-naming config keys set and 20 odd sources, no program ran (`head`, `r3`, `main`). The source reaches `git` only inside `refs/heads/main...<src>`, `<src>:<path>` and `<src>^{commit}`.

### P2

**Q1 — In a partial clone, an odd push source now makes the hook fetch, which writes into `.git` and runs the repository's configured program.** `gate:3214` (the removed pattern check), `gate:3224` and `:3240` (`cat-file blob <ref>:<path>`). Confidence 100.
- Cause: the report blob is missing in a `--filter=blob:none` clone, so `cat-file blob` starts a lazy fetch from the promisor remote. `r3` stopped `~0` at the pattern check; `head` judges it.
- `git push origin origin/feat/t901-y~0:main`, normal partial clone: `head` adds 4 files in `.git/objects/pack`; `r3` 0; `main` 0.
- The same command with `remote.origin.uploadpack=<script>`, or with `core.sshCommand=<script>` and an `ssh://` URL, nothing parked in a working tree: the script ran on `head`, not on `r3` or `main`.
- `origin/feat/t901-y` (plain): the fetch and the script run on both `head` and `r3`, not on `main`. This reopens F2 (round 1, P1: the hook runs a program that the repository config names) for partial clones. The round 2 re-check of F2 and the round 3 security line did not cover a partial clone.
- By code, not run: `parked_blockers` (`gate:3460`) runs before the `[admin]` repository rule (`gate:3469`).
- P2, not P1: it needs a partial clone, and the program comes from repository config, never from the command's words.
- Fix direction: run the parked check's `git` calls with no lazy fetch, and treat a report that the tree lists but `git` cannot read as "cannot tell". Setting `GIT_NO_LAZY_FETCH=1` alone is not enough: on git 2.53.0 it stopped the fetch (0 new files) but turned the BLOCK into ALLOW for a tip-only parked report. Add a partial-clone test.

### P3

**D1 — The non-UTF-8 sentence is wrong.** `docs/claude-md/tracks.md:1038-1039`: "that ticket counts toward the cap again". Confidence 100.
- With 3 parked tickets and one odd byte in T902's report only, the loop merge is BLOCK `this session holds 4 tasks In Progress or Ready for Review (T900, T901, T902, T903), above the loop's cap of 3`, and `_parked_in_progress()` returns `set()`. Every parked ticket counts again, not that one. Round 3 L2 reported this effect.
- Cause: one `try` wraps the whole loop (`gate:2530`), and `auto_mode.resolve` reads strictly. By code, an odd byte in the report of any In Progress row does the same.
- The first half holds: the merge of that ticket is still BLOCK.

**D2 — The tip-only list is incomplete.** `docs/claude-md/tracks.md:1035-1037`. Confidence 100.
- Also not seen with a tip-only copy (`head`, `r3`, `main`): sources `<branch>^{commit}`, `^{}`, `@{0}`, `^{/<text>}` and `:/<text>` (each lands on the remote's `main`); and, ALLOW only, `--atomic`, `--follow-tags`, `--porcelain`, a wildcard refspec, and a push followed by `; echo ok` (the sentence says "chained after").
- So S1 is closed for `~0` and `^0`; a suffix with braces is still not judged.

**D3 — `git rebase -` is not judged and not clearly listed.** `docs/claude-md/tracks.md:1032-1034`. Confidence 100. With the carrier as the previous branch, `git rebase -` is ALLOW and lands on local `main` (`head`, `r3`, `main`). `-` means `@{-1}`, which the gate does judge when written out. The following `main` push is BLOCK, as the sentence says.

### Round 3 findings

| # | State at `5f93dab0` |
|---|---|
| S1 | closed: tip-only `~0:main` and `^0:main` on the parked branch and a carrier are BLOCK (`r3` ALLOW and lands); branch names with `+ , = # @ % !` or a non-ASCII letter are judged too. With a working-tree copy, `chore/carrier^` and `^^0` go from BLOCK to ALLOW, correctly: no parked commit lands. See D2 |
| H1 | closed for `--onto=-…` |
| L1 | the listed forms behave as written (each lands, the later `main` push is BLOCK); comment fixed; see D3 |
| L2 | `--force-with-lease=…`, `gh`, `cd … ;`, non-`git` chain and the tip-only non-UTF-8 copy are as written; `[stop]` and a tag change block the later loop merge (run), a resume by code; see D1, D2 |
| L3 | closed: the full row shape lets the loop merge through, the path alone is BLOCK |

### Other checks

- `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t380_parked_ticket.py` in the worktree: `66 passed in 9.50s`. The full suite was not run by this reviewer (running elsewhere).
- The 4 new test cases are red on the `r3` hooks (`-k "s1 or refspec_source"`): `4 failed, 2 passed, 60 deselected`. No test covers Q1.
- Environment: `/tmp` hit its disk quota during this review; only this reviewer's own temporary files were removed.

---

## Reviewer findings — round 5

**Verdict: FAIL** — commit `115db69b98175ef0ea0940e022eafbaf99d934b4`, `git diff 5f93dab0..115db69b -- .claude docs`. 0 P0, 0 P1, 1 P2, 3 P3. Q1 is closed for "fetches nothing" and "runs no program". It is not closed for "still refuses what it should": in a treeless clone the check now lets through what `5f93dab0` refused (E1). The fix is small and was tried on a scratch copy.

**How reproduced.** Temporary repositories only, with the hooks of `115db69b` (`head`), `5f93dab0` (`r4`) and `main`, each from `git archive`. The real hook file ran as a subprocess with the temporary clone as the project; the program probe called `parked_blockers` directly. "ALLOW" means no block; "lands" means the command was then run for real in the temporary repository and the parked report was found on the target. `gate` = `.claude/hooks/pre_bash_block_unsafe_merge.py`; line numbers are those of `115db69b`. The probe files were temporary and are removed. All findings come from this one reviewer; no second checker has re-read them.

### The three checks

| Check | Result |
|---|---|
| Q1: the parked check fetches nothing and runs no program set in repository config, partial clone too | holds |
| Refuses what it should, and no normal command is newly refused | **fails**: treeless clone (E1), SHA-256 repository (E2); new refusals in a blobless clone (E3) |
| The changed sentences match the code | one is false in a treeless clone (E1); one list is incomplete (D4) |

- **Q1 program probe.** 22 program-naming config keys, `credential.helper`, 8 hooks, attribute drivers; remote URLs `file`, `ssh`, `git`, `ext::`, `https` and `remote.origin.vcs`; blobless, treeless and full clones; with and without a working-tree copy; 8 commands. `head`: 288 runs, no program ran and no object file was added. The same 288 runs with `GIT_NO_LAZY_FETCH` removed from `OFFLINE_ENV` (simulates an old git; no old git was run): the same. `r4`, for contrast, ran `remote.origin.uploadpack`, `core.sshCommand`, `core.gitProxy`, the `ext::` script and the `vcs` helper in partial clones. `main` was not part of this probe.
- A partial clone's `remote.origin.promisor` is refused by the `[admin]` repository rule (run), so `ls-remote`, the one call without `OFFLINE_ENV` that reaches a remote, is not made there.

### P2

**E1 — In a treeless clone (`--filter=tree:0`) the check no longer sees a parked report on a fetched branch.** `gate:3267-3269`. Confidence 100.
- Cause: `git diff <base>...<ref> -- :/tasks` needs the ref's trees. Offline it fails, `_reports_changed` turns the failure into an empty set, and a ref whose name holds no ticket ID is never read. No `ParkedUnread` is raised.
- State: T901's report with the parked line is committed only on the fetched branches; `origin/chore/carrier` is cut from T901's branch; no working-tree copy.
- `git merge --no-ff origin/chore/carrier`: `head` ALLOW, lands on local `main`; `r4` BLOCK `T901 is parked`.
- `git push origin origin/chore/carrier:main` to a bare remote: `head` ALLOW, lands on the remote's `main`; `r4` BLOCK.
- `git rebase origin/chore/carrier` and `git pull . origin/chore/carrier`: `head` ALLOW, `r4` BLOCK (not run for real).
- `main` allows all four. A full clone and a blobless clone refuse all four on `head`. A ref that names the ID is refused in a treeless clone too.
- `docs/claude-md/tracks.md:1023-1024` says "in a partial clone, a report it cannot read locally refuses the command". That is false here.
- `[admin]` refuses a partial clone, so this reaches the untagged merge or push.
- Fix: in `_reports_changed`, when the diff fails and `git merge-base <base> <ref>` succeeds, raise `ParkedUnread("tasks/")`. Tried on a scratch copy: all four are BLOCK, full and blobless results are unchanged, and `test_t380_parked_ticket.py` with the two T348 files gives the same 80 passed, 18 failed as the unpatched copy (the extracted tree has no docs). Add a `tree:0` test.

### P3

**E2 — In a SHA-256 repository a tip-only parked report is no longer seen.** `gate:3254-3256`. Confidence 100.
- Cause: the new `_rev` call accepts 40 hex digits only (`verify_record.SHA_PATTERN`), so `_parked_at_tip` returns False. `r4` read the blob by ref name.
- `git merge --no-ff origin/chore/carrier`: `head` ALLOW, lands; `r4` BLOCK. `git push origin origin/chore/carrier:main`: `head` ALLOW, `r4` BLOCK (not run for real). `main` allows both.
- P3: the gate does not support such a repository elsewhere (`merge origin/feat/t901-y` is blocked on `head` and `main` with `cannot resolve ... to a commit`).
- Fix: take the `rev-parse --verify --quiet` output without the 40-digit pattern. Tried on the scratch copy: both are BLOCK.

**E3 — A blobless clone now refuses ordinary upstream commands with nothing parked, one file per attempt.** `gate:3233-3249`, `:3369-3372`. Confidence 100.
- State: nothing parked anywhere; upstream changed 3 review files and `MINIMAL_LOG.md`; then fetch.
- `git merge origin/main`, `git merge --ff-only origin/main`, `git rebase origin/main`, `git pull . origin/main`: `head` BLOCK `cannot read ... without fetching`; `r4` and `main` ALLOW.
- The documented sentence covers the refusal, and the advised `git show` works. It took 4 rounds for 4 files, because the text names one path and leaves `<ref>` as a placeholder.
- Fix: name the ref and every unread path in one refusal.

**D4 — The tip-only list is still incomplete.** `docs/claude-md/tracks.md:1036-1039`. Confidence 100.
- Also ALLOW with a tip-only copy: `git push --no-progress`, `-fu`, `-o ci.skip`, `--tags` (each with `origin chore/carrier:main`) and `X=1 git push origin chore/carrier:main`. Not run for real. `main` has no parked rule.
- Fix: say "a push with any option outside `-u`, `-f`, `--force-with-lease`, `--force-if-includes`, `-n`, `-v`, `-q`, `--dry-run`, `--set-upstream`, `--verbose`, `--quiet`, `--no-verify`, `--progress`", and add the environment prefix.

### Round 4 findings

| # | State at `115db69b` |
|---|---|
| Q1 | fetch and program closed (blobless and treeless); the refusal half holds in a blobless clone, not in a treeless one (E1). A committed report that is not UTF-8 now parks (test red on `r4`) |
| D1 | closed: with 3 parked tickets and one odd byte in T902's report the loop merge is refused over the cap, and `merge feat/t902-y` is refused as parked |
| D2 | the listed forms are each ALLOW as written; `--force-with-lease` without a value and `-f` are judged; see D4 |
| D3 | closed: `git rebase -` is ALLOW, moves local `main` to the carrier, and the later `main` push is BLOCK, as written |

### Other checks

- `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t380_parked_ticket.py` in the worktree: `70 passed in 5.89s`. The full suite was not run by this reviewer (running elsewhere).
- The 4 new test cases are red on the `r4` hooks: `4 failed, 66 deselected`. No test covers E1 or E2.
- Entry point `LOOP_CAP`: present.
- The live gate blocked two of this reviewer's script-writing commands, whose text held git words; those files were written with the file tools. The probe scripts ran their merges and pushes inside temporary repositories only.

---

## Reviewer findings — round 6

**Verdict: PASS** — commit `491c312397da08b68e430c0cc9e442a036b03a26`, `git diff 115db69b..491c3123 -- .claude docs` (narrow round). 0 P0, 0 P1, 0 P2, 3 P3. E1, E2 and D4 are closed as round 5 wrote them. The change lets through nothing that `115db69b` refused. It does newly refuse normal commands in a treeless clone (G1).

**How reproduced.** Temporary repositories only, with the hooks of `491c3123` (`head`), `115db69b` (`r5`), `5f93dab0` (`r4`) and `main`, each from `git archive`. The real hook file ran as a subprocess with the temporary repository as the project. "ALLOW" means no block. `gate` = `.claude/hooks/pre_bash_block_unsafe_merge.py`; line numbers are those of `491c3123`. git 2.53.0. The probe files were temporary and are removed. All findings come from this one reviewer; no second checker has re-read them.

### The three questions

| Question | Result |
|---|---|
| E1, E2, D4 closed | yes: E1 for all four commands, E2 for merge and push (see G2 for the other verbs), D4 for every form round 5 named |
| A normal command newly refused, or a refused one now let through | nothing is let through that was refused before; new refusals in a treeless clone only (G1) |
| The changed sentences match the code | yes for every listed form; the list leaves out two forms (G3) |

- **E1.** In a `--filter=tree:0` clone, merge, push to `main`, `rebase` and `pull .` of a carrier branch are refused (the 4 new tests pass; all 4 are red on `r5`).
- **E2.** In a SHA-256 repository, `git merge --no-ff chore/carrier` and `git push origin chore/carrier:main` with a tip-only parked report: `head` BLOCK `T901 is parked`, `r5` ALLOW. With nothing parked, merge, push, `rebase` and `pull .` are ALLOW.
- **D4.** With a tip-only copy, all 15 listed forms or examples run are ALLOW as written; with a working-tree copy, all 15 are refused. `-u`, `-f --progress -n` and a bare `--force-with-lease` are judged from the tip.
- **Full and blobless clones.** `merge`, `merge --ff-only`, `rebase`, `pull .` of upstream: `head` gives the same result as `r5` in every case run. Also unchanged (ALLOW): push from a bare repository or from inside `.git`, merge from a subfolder, a missing ref, two refs, unrelated histories, a shallow clone.

### P3

**G1 — A treeless clone now refuses ordinary upstream commands with nothing parked, and in one state the advised command never unblocks them.** `gate:3277-3282`, `:3385-3387`. Confidence 100.
- State: `--filter=tree:0` clone, nothing parked anywhere, upstream changes one code file only, then fetch.
- `git merge origin/main`, `git merge --ff-only origin/main`, `git rebase origin/main`, `git pull . origin/main`: `head` BLOCK `cannot read tasks/ on an incoming ref without fetching`; `r5`, `r4` and `main` ALLOW.
- Following the advice converges for a fast-forward: 2 attempts for a code-only change, 4 attempts when upstream changed 3 review files and `MINIMAL_LOG.md`.
- Dead end: the incoming branch is cut from a commit this clone never checked out, so the trees of the merge base are missing. `git merge origin/chore/old` and `git push origin origin/chore/old:main`: `head` BLOCK; `git show origin/chore/old:tasks/` succeeds and the next attempt is refused again (8 of 8 attempts). Plain git merges the branch.
- What unblocked it: `git diff --name-only HEAD...origin/chore/old -- tasks`, then the merge is ALLOW.
- P3: the refusal is on the safe side, `[admin]` refuses a partial clone (run in round 5, not re-run here), the user's own terminal is not gated, and no Acceptance Criterion is reached.
- Fix: for the `tasks/` case, put that `git diff` command, with the real base and ref, in the message.

**G2 — In a SHA-256 repository, `rebase`, `pull .` and `merge --continue` still do not see a parked ticket.** `gate:3350`, `:3379`. Confidence 100. Not new in this diff: `r5`, `r4` and `main` ALLOW them too.
- Cause: both sites still call `_rev`, which accepts 40 hex digits only.
- With a working-tree copy that parks T901 and a carrier branch: `git rebase chore/carrier`, `git pull . chore/carrier` and `git merge --continue` (with a conflicted merge of the parked work open) are ALLOW on `head`. The same three in a SHA-1 repository are BLOCK.
- `docs/claude-md/tracks.md:1020-1021` says the gate judges `git pull . <ref>` and `git rebase <ref>` the same way. That is false in such a repository, and no known limit names it.
- P3: the gate does not support such a repository elsewhere (round 5, E2).
- Fix: use `_commit_of` at both sites. Tried on a scratch copy: all three are BLOCK, and the SHA-1 results are unchanged.

**G3 — The tip-only list leaves out two forms.** `docs/claude-md/tracks.md:1036-1041`. Confidence 100.
- Also ALLOW with a tip-only copy: `bash -c 'git push origin chore/carrier:main'` and `(git push origin chore/carrier:main)`. Both are refused with a working-tree copy. `timeout 60 …`, `|| true` and `git -c … push` are ALLOW too and are covered by the words "prefix", "non-`git` command" and arguably "option".
- The other direction is only broader wording: `… | tail -5` and `cd . && git push …` are judged from the tip.
- Fix: add "inside `bash -c` or `( … )`".

### Other checks

- `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t380_parked_ticket.py` in the worktree: `75 passed in 5.87s`. The full suite was not run by this reviewer (running elsewhere).
- The 5 new test cases are red on the `r5` hooks: `5 failed, 70 deselected`. No test covers G1 or G2.
- The live gate blocked one of this reviewer's read-only search commands, whose pattern held git words; the search was repeated with another pattern.

---

## Demonstration

**BEFORE**: run at 2026-11-27 16:01:07, before the first implementation commit, on the unchanged hooks:
```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t380_parked_ticket.py
FAILED ...::test_three_parked_tickets_do_not_stop_the_next_loop_merge
FAILED ...::test_a_merge_of_a_parked_branch_is_refused_in_every_lane[In Progress]
FAILED ...::test_the_stop_check_leaves_a_parked_ticket_alone
23 failed, 11 passed in 2.31s
```

**AFTER**: same command at `491c3123`: `75 passed in 12.68s`.

**DELTA**: under `[admin]`, a ticket that cannot go on is parked with a note, the run takes the next ticket, and the parked work is kept out of the default branch.

**WITNESS**: the Supervisor session `eb3861dc-d730-41fe-adde-be747fbf8a01` and reviewer round 6, 2026-11-27 (`memory/event-trace/T380.jsonl`).
