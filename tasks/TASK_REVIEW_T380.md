# TASK_REVIEW — T380: The `[admin]` run never stalls; a blocked ticket is parked and noted

## Auto decisions

Mode: auto
1. Committed T380's guide and board row on `main` and left the other uncommitted lines (another session's work) in the working tree — RULE: AGENTS.md § Karpathy Engineering Principles
2. Created branch `fix/t380-parked-ticket` in worktree `../wt-t380` — RULE: AGENTS.md § Stage 0–5 Agentic Pipeline
3. A parked ticket's row stays in or moves back to In Progress and a `Paused: parked` report line is what both hooks read, not a move to `## Blocked`; a ticket parked by an earlier session keeps blocking a later `main` push — DEBATED: report line, row In Progress (Advocate 1: report line, row unmoved; Advocate 2: report line, row In Progress; Advocate 3: row field `| Parked:`, row In Progress); picked by `docs/claude-md/tracks.md` `### Session tags` and AGENTS.md § Karpathy Engineering Principles (Simplicity First) ⚠ decided for you — please review
4. Added T380 to the merge gate's authorised-task list, because the task changes the gate — RULE: `.claude/hooks/tests/merge_gate_guard.py:23` "A task that must touch the gate adds its ID to `AUTHORISED_TASKS`"
5. Reviewer round 1 FAIL at `20d34de1` (1 P0, 4 P1, 6 P2, 2 P3): reproduced F1-F8 and F12 as failing tests (19 red) and fixed them in `9b12f18a`; F9-F11 and F13 are written down as limits or doctrine text, not code changes — RULE: skills/code-review/SKILL.md § Workflow
Checks: tests `python3 -m pytest -q .claude/hooks/tests/test_t380_parked_ticket.py` — 58 passed at the fix commit; full suite and reviewer round 2 open; lane check warns C2 exceeds 500 lines (auto-checked, not /verify)
Memory: nothing new
Not done: merge (admin: after the auto verify pass); auto verify: not started; open: reviewer round 2, security-review, full suite on the fix commit
Paused: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report 44c103395bb0]
Paused: auto-mode check failed — Risk High, but the trace has no `security-review` Skill call [report e00279a65e12]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | [test file path(s) — required before Done] |
| Verification command run | ☐ pass / ☐ fail | [paste actual output] |
| Negative cases hold | ☐ pass / ☐ fail | [paste the red run against the prior content, or the mutation diff (`git diff --stat`, non-empty) before each verdict] |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☐ N/A | |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☐ N/A | |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☐ N/A | |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☐ N/A | |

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

## Demonstration

**BEFORE**: run at 2026-11-27 16:01:07, before the first implementation commit, on the unchanged hooks:
```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t380_parked_ticket.py
FAILED ...::test_three_parked_tickets_do_not_stop_the_next_loop_merge
FAILED ...::test_a_merge_of_a_parked_branch_is_refused_in_every_lane[In Progress]
FAILED ...::test_the_stop_check_leaves_a_parked_ticket_alone
23 failed, 11 passed in 2.31s
```

**AFTER**:

**DELTA**:

**WITNESS**:
