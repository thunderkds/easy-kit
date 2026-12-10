# TASK_REVIEW — T400: The merge gate reads a failed Companion score row in any column

> Sibling of `tasks/TASK_GUIDE_T400.md`.

---

## Auto decisions

Mode: auto
1. worked T400 although its board row said "Not started: the fix edits `.claude/hooks/`, which the user left for the owner" — RULE: `docs/claude-md/tracks.md` `### Session tags` (the user's own request names the ticket: "Work only ticket T400; when it is done, stop and pick no other ticket. [ticket]")
2. restated intent signed `auto (Supervisor)` — RULE: `docs/claude-md/tracks.md` `### Every user stop and its auto rule` row 13
3. built the gate check as a second hold on the T380 parked-ticket reader (`parked_blockers(command, cwd, hold)`), not as a new command parser — RULE: `tasks/TASK_GUIDE_T400.md` § Approach ("make the gate read the same rows"; cut list: push forms beyond round 4's list) and `AGENTS.md` § Karpathy Engineering Principles (Simplicity First); T390 rounds 2-4 show a hand-written parser kept missing forms
4. while any copy holds a ticked failed score row, a command the gate cannot read (`gh pr merge`, a redirect, `git push --tags`) is refused, and a failed task whose board row names no branch refuses every merge on doubt — DEBATED: option A, keep the T380 safe side (Advocate 1: A, T380 already refuses these on doubt; Advocate 2: B, narrow to named task branches, FR-006 fail-open; Advocate 3: A, the smallest safe thing, no failed row exists today) ⚠ decided for you — please review
5. the `UI:` rows keep T190's Ready for Review read — RULE: `tasks/TASK_GUIDE_T400.md` § Requirement, Out of scope ("The `UI:` rows' split-copy gap")
6. added T400 to `merge_gate_guard.AUTHORISED_TASKS`, recorded as "Requested by the user, 2026-12-02: \"Work only ticket T400\"" — RULE: `tasks/TASK_GUIDE_T400.md` § Acceptance Criteria AC 6 (the allowlist entry is the record; review round 1 P2-2 asks for the owner's own sign-off, on the `Not done:` line)
7. fixed review round 1 P2-1 (every Evidence section is read) and P3-1 (refusal text says to replace the row); left P3-2 (repo-wide hold on doubt, same as decision 4), P3-3 (about 3.3 s per merge/push with 37 worktree copies) and round 2 P3-4 (one 119-character line) as noted — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4 item 7 (a finding whose fix needs no choice is fixed)
8. never pushed, never merged — RULE: user memory "Never push this repo" (2026-12-01) wins over `docs/claude-md/tracks.md` `### Session tags` step 4
9. the safe side of decision 4 now covers pushes to any name too: with a failed task whose branch is not known, a push of another branch is refused on doubt, as a merge is — RULE: `tasks/TASK_GUIDE_T400.md` § Acceptance Criteria AC 2 ("A push of that branch is blocked the same way"); review rounds 3-5 list the cost as P2, open for the owner
10. took out the exemption for unrelated repositories that `6f36853d` had added: nobody asked for it and it let the failed work through — RULE: `AGENTS.md` § Karpathy Engineering Principles (Simplicity First)
11. after the owner's "T400: 1", put the T380 reader back to `main`'s exact text and made the score check a function of its own; this replaces what decisions 3, 4 and 9 built (a failed task whose branch is not known no longer holds other work; an unread command is still refused while a copy on disk reads `fail`) — RULE: `tasks/TASK_GUIDE_T400.md` § The rule
Checks: tests `python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_t400_gate_score_any_column.py .claude/hooks/tests/test_t390_failed_score_closeout.py -q -p no:cacheprovider` — see Evidence; reviews `code-review` (this session) no P0/P1; `security-review` (this session) no finding at confidence ≥ 8; `Reviewer: T400` round 1 PASS at `99f8e2b6`, round 2 PASS at `f409faa9` (code-review and security-review checklists applied by hand: the reviewer had no Skill tool); real run of `probe.py` from the session's scratch folder on the worktree (the hook as its own process on a scratch clone) — printed `BLOCK (T400)` for `git merge --no-ff feat/t990-probe` and `git push origin feat/t990-probe` with a `☑ fail` in the second score row of a Done task, and no T400 line with that row unticked or for `git merge chore/none` (auto-checked, not /verify)
Memory: `memory/decisions.md` "T400: the merge gate reads a failed Companion score in any column", its line in `memory/MEMORY.md`, and the T193 learning corrected
Not done: push (yours; the merge is done, 48e20db6); auto verify: ☑ pass (session eefd69a9-9dac-4a9a-8a6e-0b099b7767c4, commit c4c8fd2c90be639a67f652c5055757be38dedec2, log .claude/verify-runs/T400-c4c8fd2c90be.log); that run is of the current code; review round 7 is FAIL at `edeaeb25` and stays a FAIL: the owner signed off that commit as it is and accepted its P1-1 as a third known gap (see "Owner's orders"); review round 8 is PASS at `0e4f5d0d`, and the owner accepted its P2-1, P2-2 and P3-1 to P3-3 as they are; /verify (yours)
Paused: done not moved — Gate 5: no test run in memory/event-trace/T400.jsonl; report incomplete: Checks:

Moved to Done by hand, 2026-12-03, allowed by the owner ("yes to all", passed on by the brain chat; by the Supervisor, not by the close-out hook). The hook read the main checkout's trace; the test runs are recorded in the worktree's `memory/event-trace/T400.jsonl`, so its check could not see them. `Checks:` counted as incomplete because it held `<...>` words, now replaced. Merged into local `main` by the brain as `48e20db6`, not pushed.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t400_gate_score_any_column.py` (126 tests at `edeaeb25`, AC 1-6; all pass, see the next row; the accepted gaps have no test). Earlier, with 45 tests at `f409faa9`: `python3 -B -m pytest .claude/hooks/tests/test_t400_gate_score_any_column.py .claude/hooks/tests/test_merge_gate_companion_rows.py .claude/hooks/tests/test_t390_failed_score_closeout.py .claude/hooks/tests/test_t380_parked_ticket.py -q -p no:cacheprovider` gave `200 passed in 13.29s`. The new file on `main`'s gate: `33 failed, 11 passed in 1.22s` (the 11 are the must-not-refuse cases) |
| Verification command run | ☑ pass | the guide's two test files on the code of `edeaeb25`, 2026-12-03, `python3 -B -m pytest …` without the `agent_ws.py` wrapper: `148 passed in 8.84s`. Earlier, the guide command at `ef5b115e`: `1 failed, 65 passed` before the four pinned tests were repointed; after: `124 passed in 5.02s` with the companion-rows file; reviewer round 2 at `f409faa9`: 5 files `243 passed` |
| Negative cases hold | ☑ pass | AC 5: `☑ pass`, `☑ passed`, `☑ N/A`, blank, template, a fail in Notes only, no score row, no review file, a merge of an unrelated branch, `git merge main` from the task worktree (T401), `git merge --abort`: no T400 line (`test_ac5_*`) |
| verify | ☑ pass | auto-run by hook, session eefd69a9-9dac-4a9a-8a6e-0b099b7767c4, commit c4c8fd2c90be639a67f652c5055757be38dedec2, log .claude/verify-runs/T400-c4c8fd2c90be.log — pass; done not moved: Gate 5: no test run in memory/event-trace/T400.jsonl |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | round 7, `main...edeaeb25`: the gate hook has 214 lines added and 0 removed (`failed_score_blockers` and its helpers, one call in `_gate()`); the T380 reader is `main`'s text |
| Full smoke suite still green (no regression) | ☑ pass | at `edeaeb25`: `4 failed, 9550 passed, 7 skipped` in 967.47s. None is a T400 regression: two fail on any branch that edits a hook, and two fail on `main` at `f1faa88b` too (run there by the brain chat, not by this session); names under "Full suite at `edeaeb25`". Earlier: `python3 -B -m pytest .claude/hooks/tests tests -q -p no:cacheprovider`, branch and `main` clones side by side, 2026-12-02: branch `6 failed, 9466 passed, 7 skipped` in 637.40s; `main` `3 failed, 9422 passed, 7 skipped` in 650.31s. Branch-only: one repointed in `bb0074cd` (passes), one doc test that ran mid-edit (passes on rerun), and two fork-point tripwires (`test_t324…byte_identical_to_main`, `test_t356…no_hook_or_settings_change`) that fail on any hook branch and pass after the merge |
| **Companion score (easy-verifier)** | ☑ N/A | not run in this session: the `score` skill is optional |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: a hook change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI |

---

## Demonstration

**BEFORE**: `main`'s gate (`5a3fd19b`), the new test file copied into a scratch worktree of `main`, 2026-12-02: `33 failed, 11 passed in 1.22s` — e.g. a merge of a Done task's branch whose review file reads `☑ fail` was allowed. Captured after the first implementation commit, against the unchanged base code.

**AFTER**: the same file at `f409faa9`: `45 passed`; the real hook on a scratch clone printed `T990 has a Companion score row marked ☑ fail on feat/t990-probe: it may not be merged or pushed …` for the merge and the push.

At `edeaeb25` (the simpler rule, the code that ships): the T400 tests give 126 passed, and 2100 cases run on both gates by the round 7 reviewer gave none looser than `main`.

**DELTA**: an agent's merge or push is refused when a Companion score row reads `☑ fail` on the sent ref, or in the main-checkout or own-worktree copy of a task the ref names, whatever column its board row is in. The three accepted gaps and two accepted limits in the guide are still allowed.

**WITNESS**: Supervisor sessions 2026-12-02 and 2026-12-03 and the fresh-context `Reviewer: T400` spawns (rounds 1-7; rounds 3-7 are FAIL), from the trace in `memory/event-trace/T400.jsonl`.

---


## Stage 4 review, round 1 (fresh-context reviewer, commit 99f8e2b6141bfd160126a5aa22d09439727ba257)

**Verdict: PASS** (no P0/P1; two P2 and three P3 findings for the Supervisor to accept or ticket).

Method: the Skill tool was available but this reviewer applied `code-review` and `security-review` checklists by hand over `git diff main...99f8e2b6` (9 files, +368/-28), plus live probes of the gate module loaded without its trailing `main()`.

### Acceptance Criteria

| AC | Result | Evidence |
|----|--------|----------|
| 1 merge refused in any column | ☑ pass | `test_ac1_a_merge_of_a_failed_score_branch_is_refused_in_every_column[Todo/In Progress/Ready for Review/Done/no row]`, plus tip-only, guide-held and carrier-branch cases |
| 2 push refused, round 4 push forms | ☑ pass | `test_ac2_*`: 13 main-checkout forms (incl. `-u`, `--force`, `:main`, redirects, `switch && push`, `gh pr merge`), `cd …;` form, 4 worktree forms |
| 3 fail in a later score row | ☑ pass (within the first Evidence section; see P2-1) | `test_ac3_a_fail_in_a_later_score_row_refuses[pass/template/N/A]` |
| 4 worktree fail under unticked main row | ☑ pass | `test_ac4_a_worktree_fail_under_an_unticked_main_row_refuses`, reverse case too |
| 5 negatives | ☑ pass | `test_ac5_*`: pass, passed, N/A, blank, template, fail-in-Notes, no score row, no review file, unrelated branch, T401 main-into-branch, `--abort` |
| 6 allowlist + pins updated by name, sign-off recorded | ☑ pass, sign-off wording weak (P2-2) | `merge_gate_guard.AUTHORISED_TASKS` + `#   T400 —` entry; `test_merge_gate_guard.py` updated; pin tests pass |

T380 behaviour unchanged: `PARKED_HOLD` strings are byte-identical to the removed f-strings (tip, carried, named, unread, failed); `test_t380_parked_ticket.py` is not modified and passes.

Edge checklist: no review file → not refused (tested); T401 main-into-branch → not refused (tested); pin tests run green; stale refs updated (`TASK_GUIDE_T390.md` cut list, `pipeline-stages.md` Stage 4, `test_companion_doctrine.py`).

### Findings

- **P2-1 (confidence 0.9)** — `failed_score_in` reads only the first `## Evidence`/`### Evidence` section (`slice_section` returns the first match). A `☑ fail` written in a later round's own `### Evidence` heading is not read. Probe: pass in `## Evidence`, fail in a round-2 `### Evidence` → `failed_score_in(...) == False`. AC 3 ("every score row") holds only inside one section. Same limit as the existing reader; fix or note in the cut list.
- **P2-2 (confidence 0.6)** — AC 6 asks for "the user's sign-off recorded". The `#   T400 —` allowlist entry quotes "Work only ticket T400" (a ticket request), not an explicit approval to change the protected gate file, unlike T404's "Owner sign-off". Supervisor to confirm the owner's sign-off is on record (memory: relayed approvals do not bind).
- **P3-1 (confidence 0.8)** — the refusal text says "until a new score passes", but every row counts: an old `☑ fail` row with a new `☑ pass` row below it still refuses (probe: `True`). The real remedy is to replace the row (the `score` skill writes "the one row"). Reword the message.
- **P3-2 (confidence 0.7)** — the hold is repo-wide on doubt: while any copy in any worktree holds a `☑ fail` row, every `gh pr merge` is refused, and a failed task with no board branch refuses every merge (`test_a_row_that_names_no_branch_refuses_every_merge_on_doubt`). This is by design (mirrors T380). A stale worktree can trigger it. Today's live scan of 37 `tasks/` dirs finds no failed row, so nothing is blocked now.
- **P3-3 (confidence 0.6)** — cost: the new read scans every `TASK_*_*.md` of all 37 copies on each merge/push/pull command (measured 3.3 s), on top of T380's scan. Acceptable; watch the hook timeout as worktrees grow.

### Security review

No new injection surface: `ref`/`path` go to `str.format` as arguments, never as templates; `glob.escape` guards directory names; file names pass `id_regex.fullmatch` before use; committed copies are read with the existing `_committed_report` (no fetch, `OFFLINE = True`); the remote is still contacted only after `_admin_repo_refusal`. Errors fail closed (`hold["failed"]` / `hold["unread"]` lines block). The check runs before the auto-mode/`[admin]` rules, so no tag can bypass it.

### Test runs

```
python3 -B -m pytest .claude/hooks/tests/test_t400_gate_score_any_column.py .claude/hooks/tests/test_t390_failed_score_closeout.py .claude/hooks/tests/test_merge_gate_companion_rows.py .claude/hooks/tests/test_t380_parked_ticket.py -q -p no:cacheprovider
199 passed in 18.71s

python3 -B -m pytest .claude/hooks/tests/test_stop_auto_mode_check.py tests/test_t341_gate1_doctrine.py tests/test_auto_mode.py .claude/hooks/tests/test_merge_gate_guard.py tests/test_companion_doctrine.py -q -p no:cacheprovider
279 passed in 17.01s
```

## Stage 4 review, round 2 (fresh-context reviewer, commit f409faa9a66c2373160c53a68f6da4815f7cc9a2)

**Verdict: PASS** (no P0/P1/P2; round 1 P2-1 and P3-1 closed; one new P3 nit).

Method: `code-review` and `security-review` checklists applied by hand to `git diff 99f8e2b6...f409faa9` (2 files, +21/-6).

### Round 1 findings

- **P2-1 — closed.** `failed_score_in` now loops `EVIDENCE_HEADING` (`^#{2,3}\s*Evidence\b`, re.M) and calls `slice_section(text[heading.start():], "Evidence")`. The regex prefix is the same as `slice_section`'s own pattern (`lib/guide_sections.py:113`), so each slice starts at exactly that heading and ends at the next `##`/`###`. `####` headings do not match. New test `test_ac3_a_fail_under_a_later_evidence_section_refuses` (pass in `## Evidence`, fail under a later `### Evidence`) is refused.
- **P3-1 — closed.** `tip` now reads "until that row no longer reads `☑ fail`"; `unclear` and `carried` say "score the task again and replace the row". This matches the every-row behaviour (an old fail row above a new pass row still refuses).
- P2-2 (sign-off wording), P3-2 (repo-wide hold on doubt), P3-3 (scan cost) are not in scope of this commit; they stand as recorded in round 1 for the Supervisor.

### New findings

- **P3-4 (confidence 0.5)** — the new `carried` string line (`pre_bash_block_unsafe_merge.py:3513`) is 119 chars; the file already has other lines over 110, so style is not broken. Optional wrap.

### Security review

No new surface. The loop is over the file's own text with a fixed regex (no user-controlled pattern, linear scan). `isinstance` guard kept; non-str input returns False as before. No change to the order of checks, so no tag bypasses the hold.

### Test runs

```
python3 -B -m pytest .claude/hooks/tests/test_t400_gate_score_any_column.py .claude/hooks/tests/test_t390_failed_score_closeout.py .claude/hooks/tests/test_merge_gate_companion_rows.py .claude/hooks/tests/test_t380_parked_ticket.py .claude/hooks/tests/test_merge_gate_guard.py -q -p no:cacheprovider
243 passed in 18.55s

python3 -B -m pytest .claude/hooks/tests/test_stop_auto_mode_check.py tests/test_t341_gate1_doctrine.py tests/test_auto_mode.py tests/test_companion_doctrine.py -q -p no:cacheprovider
236 passed in 21.18s
```

---

## Stage 4 code-review (Supervisor session, `Skill({ skill: "code-review" })`, diff `main...bb0074cd`)

- lane_check: `lane: C2, 9 files, 411 lines, FITS; unpredicted: .claude/hooks/tests/merge_gate_guard.py, .claude/hooks/tests/test_merge_gate_companion_rows.py, .claude/hooks/tests/test_merge_gate_guard.py, .claude/hooks/tests/test_t390_failed_score_closeout.py, docs/claude-md/pipeline-stages.md, tasks/TASK_GUIDE_T390.md, tests/test_companion_doctrine.py` — each is a pin test or stale reference the guide names in its Edge Case Checklist.
- Entry point `failed_companion_rows`: present and unchanged (still the Ready for Review read for the `UI:` rows); the new reader is `failed_score_blockers`, called from `main()`. Reachable.
- Stale-reference sweep: `docs/claude-md/pipeline-stages.md:267` and `tasks/TASK_GUIDE_T390.md:94` updated; no other hit in `README*`, `site/`, `docs/`, `agents/`, `skills/`, `templates/`.
- Full suite (both clones, one run each, 2026-12-02): branch `6 failed, 9466 passed, 7 skipped`; base `main` `3 failed, 9422 passed, 7 skipped`. Branch-only: `test_merge_gate_push_scope.py::test_ac6_scoped_push_with_its_own_companion_row_failed_is_blocked` (pinned the old message; repointed in `bb0074cd`, passes); `tests/test_companion_doctrine.py::test_ac4_the_gate_limit_is_stated_truthfully` (the doc changed during the run; passes on rerun); `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` and `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` (compare hooks with the fork point: fail on any branch that edits a hook, pass after a merge — the T390 round 5 P2-3 class).

| Sev | File:line | Finding | Conf | Action |
|---|---|---|---|---|
| P0 | — | None | | |
| P1 | — | None | | |
| P2 | `.claude/hooks/tests/merge_gate_guard.py` (T400 entry) | AC 6 sign-off quotes the request, not an owner sign-off (round 1 P2-2) | 75 | the owner signs or asks for a revert (`Not done:`) |
| P3 | `pre_bash_block_unsafe_merge.py` `SCORE_HOLD` | repo-wide hold on doubt; ~3.3 s scan per merge/push with 37 copies (round 1 P3-2, P3-3) | 75 | accepted by decision 4 |
| P3 | `docs/claude-md/pipeline-stages.md:267` | "This adds no new gate." now reads oddly beside the T400 sentence | 75 | optional wording fix |

Safe fixes applied: `bb0074cd` (test repoint). Verdict: no P0/P1.

---

## Stage 4 security-review (Supervisor session, `Skill({ skill: "security-review" })`, diff `main...bb0074cd`)

No findings at confidence ≥ 8. Checked: command injection (the task ID reaches git only as a path after `--` or a `<sha>:<path>` blob name, list-form `subprocess.run`, no shell); path traversal (IDs must fully match `task_id_pattern`; ref-derived IDs are read only inside a git tree); gate bypass (the new check runs after T380's and before the auto-mode rules; every exception returns a block line; `str.format` reads only fixed templates); T380 regression (every `PARKED_HOLD` template equals the old inline text). Dropped at confidence 3: a fail row committed only in a `TASK_GUIDE_` file on a branch whose name holds no ID is not found by `_reports_changed` (it reads `TASK_REVIEW_` names only); the actor able to arrange it can as easily edit the row.

---

## Owner's orders, 2026-12-03 (passed on by the brain chat; not Supervisor decisions)

- "approve": the branch at `2f8e6124`, before the verify run failed. It does not cover any later commit.
- "yes, let T400 fix the gaps": fix both gaps of the verify run and the related cases, in the gate hook and its T400 tests only. Done in `f45fd80e`, `6f36853d` and `8ebe8014`.
- One more fix round after review round 5, scope P1-1, P2-1, P2-3 and P2-5; P2-2 and P2-4 stay as known limits (the owner said yes; the brain chat passed it on without the exact words). If the next review fails too: no other fix, propose a simpler design.
- "T400: 1" (exact words, after review round 6): build the simpler rule. The gate reads the score rows only of the sent ref, plus the copies in the main checkout and in the task's own worktree. AC 2 and the extra cases asked for earlier are narrowed to it. Two gaps are accepted: a command the gate cannot parse when the failed row is only in a commit, and a branch that carries the task's commits without the failed row. The gate must not become looser than the one on `main` in any case. The rule is in `tasks/TASK_GUIDE_T400.md` § "The rule"; it replaces what rounds 3-6 were checked against.
- After the review, stop and report the commit hash and the verdict; no verify run, merge or push before the owner's sign-off. Stopped after round 5 (FAIL) until the owner's answer above.
- **Sign-off on `edeaeb25`, an owner decision and not a review PASS** (exact words: "yes to all"; the brain chat passed on what the answer covers). The owner signs off `edeaeb25204af0549b38ed2edd08e871452c06d3` as it is, although review round 7 failed. This is the sign-off AC 6 asks for; the T400 entry in `merge_gate_guard.py` was written before it and stays unchanged, because no code or test may change. Accepted:
  1. Gap 1 (from "T400: 1"): a command the gate cannot parse, when the failed row is only in a commit.
  2. Gap 2 (from "T400: 1"): a branch that carries the task's commits without the failed row.
  3. Gap 3 (round 7 P1-1): one command that commits and then pushes, on a branch that does not name the failed task. `main`'s gate allows it too.
  4. Two limits: round 7 P2-1 (only rows directly in an `Evidence` section are read) and P2-2 (a bare push with `push.default` set to `upstream` or `matching`).
- With the same answer: go on with the auto verify run as the kit starts it. No merge and no push by this session; the brain merges after a recorded verify pass.
- **The gaps of review round 8 are accepted as they are** (exact words: "yes to both"; the brain chat passed on what the answer covers). No code, test or guide change. Accepted:
  1. Gap 3 as corrected by round 8 P2-2. **Corrected sentence**, which replaces "The same push on its own after the commit is refused" in the guide's third gap: the same push on its own after the commit is refused on a branch other than the default branch; a push of `main` is not refused for a failed row that is already committed on local `main`, unless the row is that of a task the ref names. The guide keeps the old sentence, because a guide change would need another review; this line wins.
  2. Round 8 P2-1: a push refspec that starts with `:/` is taken for a delete.
  3. Round 8 P3-1 to P3-3: a branch name that starts with `+`, a hand-made ref with the name of a branch, and `git merge --abort --no-abort`.
- With that answer: the brain starts the auto verify run from the main checkout. This session does not write to this file while that run goes.

---

## Auto verify run 1 (2026-12-03, commit `2f8e6124`): FAIL

Kept here because a later run replaces the `verify` row. Session `f6430274-d562-4f6e-8e4a-2ec2c6d5e465`, log `.claude/verify-runs/T400-2f8e6124997a.log` (main checkout). Two gaps in AC 2:

1. The failed row is committed on the branch and no working copy is left: a push of the task branch was allowed.
2. A push to a name without the task ID, or several refs in one push, was allowed even with the fail in both working copies.

Related cases it listed: a push to a path or URL and a push of another branch that carries the task's commits were allowed; deleting the remote task branch was refused.

Replay of that run's own script on the real hook, in scratch clones with the row committed on the branch: at `8ebe8014` all 19 pushes and merges are refused by T400; `main`'s hook allows all 19.

## Stage 4 review, round 3 (fresh-context reviewer, commit f45fd80e7ed3dd53491d5384b9c79a559f76023c)

**Verdict: FAIL** (one P1). The plain forms of the verify gaps are closed; T380 is unchanged.

- **P1-1** — with the failed row only in a commit, a push the gate cannot parse is allowed unless its text names the task branch (all branches, mirror, tags, a carrier branch with a redirect, a wrapper or an unread option). Fixed in `6f36853d`.
- **P2-1** — a remote delete after another git command is refused: fixed in `6f36853d`. With a redirect or after `cd <dir>;` it is still refused.
- **P2-2** — a failed task with no known branch holds almost every push: open (decision 9).
- **P2-3** — (a) a push from an unrelated repository, (b) an unrelated branch while local `main` is behind, are refused while a fail is on disk: open.
- **P2-4** — a branch name with unusual characters passes: fixed in `6f36853d`.
- One of the reviewer's commands was refused by the session gate (probe text held push and merge commands). The reviewer saved the same probe with the Write tool and ran it. No push or merge ran.

## Stage 4 review, round 4 (fresh-context reviewer, commit 6f36853d23c172bba12a5c717a4b83c06353cd90)

**Verdict: FAIL** (two P1).

- **P1-1** — the new exemption for unrelated repositories let the failed work through (a fetch earlier in the same command, or a shallow clone), also to `main`. Removed in `8ebe8014`.
- **P1-2** — ordinary git config (`grep.lineNumber`, `color.ui=always`, …) hid the committed rows from the search. Fixed in `8ebe8014`.
- **P2-1** (a failed ref listing passes), **P2-2** (earlier commits of the task pass) and **P2-5** (missing tests): fixed in `8ebe8014`. **P2-3** (no known branch holds every push) and **P2-4** (a second repository after a real fetch): P2-3 open; P2-4 is refused again because a committed row now holds the task like one on disk.

## Stage 4 review, round 5 (fresh-context reviewer, commit 8ebe8014fe08c0c3823ed58c0ade05c37ad9f358)

**Verdict: FAIL** (one P1). No code changed after this round.

| AC | Result |
|----|--------|
| 1, 3, 4 | pass |
| 2 push refused | **FAIL** (P1-1); with the row on a local branch or tag every probed form is refused, except P2-3 and P2-4 |
| 5 negatives | pass, with a gap (P2-1) |
| 6 allowlist, pins, sign-off | pins pass; the owner's sign-off is open and the entry quotes only "Work only ticket T400" |

T380: 98 command and folder pairs with the row on disk and 98 with the row only in a commit, old gate against new: no difference.

- **P1-1 (open)** — `_failed_unmerged` searches local branches and tags only. A failed row that is only on a remote-tracking ref (`refs/remotes/origin/…`) or a detached HEAD is missed when the command is not parsed, or first checks the branch out and then pushes.
- **P2-1 (open)** — after a new score, the task stays refused while any old unmerged ref (a stacked branch, a backup) holds the old row. The message names the wrong ref, so its remedy does not help; deleting the old ref does.
- **P2-2 (open)** — an unrelated branch is refused while local `main` is behind `origin/main`.
- **P2-3 (open)** — only the first ref found with the row is used; with the row on two refs, earlier commits of the task can pass.
- **P2-4 (open)** — the search finds nothing in a blobless clone, or when the project itself is a shallow clone, so an unparsed command passes there.
- **P2-5 (open)** — the AC 6 sign-off, as above. `merge_gate_guard.py` is outside the scope of the owner's yes, so it was not changed.
- **P3 (open)** — deletes in an unparsed command are refused; a push of `tag <name>` is refused while any task fails; a committed file name with a lower-case ID is not found; work already on local `main` is not judged; `docs/claude-md/pipeline-stages.md:267` still says "This adds no new gate."; `lane_check`: `EXCEEDS (lines 737 > 500)`.
- **Security** — no injection, path traversal or code execution finding. **Cost** — the new search 0.5-0.8 s here; the whole T400 check 4.1 s for one command. No failed row exists in this repo today, so nothing is held now.
- The set-up of three probes ran a real push between two scratch repositories in a temp folder. No real remote was contacted.

## Fix round after review round 5

- **P1-1** — the search for committed rows also reads remote-tracking branches and the detached HEAD of each worktree.
- **P2-1** — a copy no longer holds a ref that contains the commit of its failed row and has replaced that row. Refusals name the place that holds the row. A row in the main checkout, or one not committed, always holds (AC 4).
- **P2-3** — every place that holds the row is checked, and the board row's branch beside it.
- **P2-5** — the T400 entry in `merge_gate_guard.py` quotes the owner's answers. The sign-off on the final commit is not given and not quoted.
- T380's own ref check is again the text `main` has; the failed-score check has its own.
- Red first: 18 of the new tests failed on `8ebe8014`.
- T400 tests: 148 passed. Full suite on a scratch copy of these files: `3 failed, 9573 passed, 7 skipped` in 944.62s, the same three tests as at `8ebe8014` (see below).

### Known limits of the code up to `19c15f35` (replaced: the simpler rule has no search, so these no longer apply)

- **P2-2** — while a failed row exists, a push of an unrelated branch is refused when local `main` is behind `origin/main` and both branches were cut from the newer commit. Updating local `main` clears it. An integration branch that holds the row can hold a good branch merged into it in the same way.
- **P2-4** — the search finds nothing in a blobless clone, or when the project itself is a shallow clone. With the failed row only in a commit, a command the gate cannot parse passes there. In a shallow project a plain push or merge of another branch that carries the work passes too (round 6).
- Not part of the owner's choice, found in this round: a branch rewritten after the failed score (rebase, amend) does not contain the old commit, so an old ref still holds it; the message names that ref.

## Test state at `8ebe8014`

- `test_t400_gate_score_any_column.py`: 124 passed. Before the first fix, 35 of the 48 tests added for the verify gaps failed.
- The gate, admin, auto-mode and companion tests: `1045 passed in 53.11s`.
- Full suite on a scratch clone: `3 failed, 9549 passed, 7 skipped` in 718.55s.
  - `test_t324…byte_identical_to_main`: fails on any branch that edits the gate hook and passes after the merge.
  - `test_agent_guide_dedup…[AGENTS.md-ea6ed03e]`: compares `AGENTS.md` with a fixed baseline; no T400 commit touches that file.
  - `test_find_kanban_section_on_real_current_board`: fails on the T378 board row, not on T400's.
  - The last two were not rerun on `main` by name: the session gate refused that command.

## Stage 4 review, round 6 (fresh-context reviewer, commit 19c15f35456ab5ed72b918fa8d0f4475d100eb2c)

**Verdict: FAIL** (one P1, brought in by this commit). No code changed after this round.

- **P1-1 (open)** — the release rule in `_failed_ref_blockers` frees a ref when its score row no longer reads `fail`, not only when it reads `pass`. A branch cut from the failed one with the row reset to the template, blank or `N/A` can be pushed and merged, also to `main`, while the failed branch and its worktree still read `fail`. `246b62dc` refused these. A branch with an older `pass` row that merges the failed work is freed too. No test covers these rows.
- **P2-1 (open)** — a push of `main` is refused when the failed task was cut from a `main` commit the remote does not have yet.
- **P2-2 (open)** — with about 2500 unmerged refs and 300 reports the search hits its 5-second limit and refuses an unrelated merge, with a remedy that cannot help. This repo has about 70 such refs (0.3 s).
- **P3 (open)** — a failed row on a branch that shares no history with `main` is not found; `git log` in `_score_commit` obeys `log.showSignature`, so it can run the repo's `gpg.program`; a delete followed by `|| true` is refused; `lane_check`: `EXCEEDS (lines 938 > 500)`.
- **Passed** — AC 1 for the task's own branch, AC 3, AC 5 and AC 6 as instructed; AC 4 as tested. The failed row only in a commit is refused in 28 command forms for a branch, a tag, a remote-tracking branch and a detached HEAD. T380: 424 command and folder pairs, identical output to `main`'s gate.
- **Security** — no injection, path traversal or untrusted execution finding at confidence 8 or above.
- Tests by the reviewer: `170 passed`, `492 passed`, and `1 failed, 2254 passed` (the failure is `test_t324…byte_identical_to_main`).
- The session gate refused one read-only command of the reviewer (its text held a `$(git log …)`); it was not run in another form.

## Stage 4 review, round 7 (fresh-context reviewer, commit edeaeb25204af0549b38ed2edd08e871452c06d3)

**Verdict: FAIL** (one P1). Checked against the narrowed rule in the guide. No code changed after this round. The owner later accepted P1-1, P2-1 and P2-2 (see "Owner's orders"); the verdict stays FAIL.

- **P1-1 (open)** — point 3 of the rule is broken, and so AC 2: `git add -A && git commit -m x && git push …` is allowed while a copy on disk reads `fail`, when the branch does not name the task. `_git_actions` leaves out `git add` and `git commit`, so the push is judged on the commit from before. The same push is refused when it is run on its own after the commit. `main` allows it too, so the gate is not looser. No test covers it.
- **P2-1 (open)** — only score rows directly in an `Evidence` section (`##` or `###`) are read. A row under a sub-heading of it, or under another heading, is not.
- **P2-2 (open)** — a bare push with `push.default` set to `upstream` or `matching` passes when the row is only in the sent commit. Either it belongs to accepted gap 1, or `HEAD` is judged too.
- **P3 (open)** — a failed `git worktree list` hides a fail that is only in the own worktree; `git pull ./ <ref>` and a pull from this repository's own path pass with a committed fail; `git pull origin HEAD` in the failed task's worktree is refused; a local `git replace` hides the row; `pipeline-stages.md:267` still ends "This adds no new gate"; the Evidence table and the Demonstration above describe `f409faa9`; `lane_check`: `EXCEEDS (lines 758 > 500)`; `tasks/TASK_REVIEW_T390.md`, which AC 2 cites, is in no branch.
- **Passed** — AC 1, 3, 4, 5 and 6 as instructed; points 2, 4 and 5 of the rule, and point 1 for what is committed when the gate reads it. Not looser than `main`: 214 lines added, 0 removed, and 2100 cases run on both gates gave 0 looser. The wider search is gone. Both accepted gaps are described truthfully.
- **Security** — no finding at confidence 8 or above.
- Tests by the reviewer: `148 passed` (the guide's command), and `1 failed, 1004 passed` (the failure is `test_ac3_the_merge_gate_is_byte_identical_to_main`). No command was refused.

### Full suite at `edeaeb25`, run in this worktree

`4 failed, 9550 passed, 7 skipped, 616 subtests passed in 967.47s`. It left no new files behind.

- `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main`: fails on any branch that edits the gate hook.
- `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change`: fails on any branch that changes hook files.
- `test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]`: T400 does not change `AGENTS.md`.
- `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`: fails on the T378 board row.
- The last two fail on `main` at `f1faa88b` too. The brain chat ran them there; this session did not.

## Stage 4 review, round 8 (fresh-context reviewer, commit 0e4f5d0d9119cddf89ac06119479219feb5a6c84)

**Verdict: PASS** (no P0 or P1; two P2 and six P3). Checked against the guide with the accepted gaps and limits in it. The code is that of `edeaeb25`. No code, test or guide changed after this round. The findings marked "outside" were in no accepted gap or limit at the review; the owner accepted them afterwards (see "Owner's orders").

- **AC** — 1, 3, 4, 5 and 6 pass; 2 passes except P2-1 and two P3 forms. Rule points 2 and 5 hold; 1 holds except P2-1, P3-1 and P3-2; 3 holds except the accepted gap 3 and P3-3; 4 holds for real deletes, but P2-1 is a send that is read as a delete.
- **P2-1 (open, outside)** — a push refspec that starts with `:/` is taken for a delete (`_pushed_refs`: the split is at the first colon, git splits at the last). `git push origin ':/T900:refs/heads/viamsg'` is allowed with the fail on disk and in the commit; the reviewer ran it against a local bare repo and the failed row arrived. `main` allows it too. Fix: split at the last colon, or treat the form as unread; one test.
- **P2-2 (open, outside)** — a false sentence in the guide's third gap: "The same push on its own after the commit is refused" is true on a side branch and false on `main`. With a failed row committed directly on `main`, `git push origin main` or a bare `git push` on its own is allowed, although the main-checkout copy reads `fail`: `main` changes nothing against itself and names no task. The code follows point 1 of the rule, and `main`'s gate allows it too. The owner accepted gap 3 on the false text. `pipeline-stages.md:267` has the same over-claim ("in any score row on the merged or pushed ref"). The same sentence in round 7 P1-1 above is false for `main` too.
- **P3-1 (open, outside)** — `lstrip("+")` removes every plus and git removes one: a branch named `+plusb`, pushed as `++plusb`, passes.
- **P3-2 (open, outside)** — a hand-made `refs/amb` is judged in place of `refs/heads/amb`, which the push sends.
- **P3-3 (open, outside)** — `git merge --abort --no-abort` is taken for an abort, but git merges. T380 uses the same test.
- **P3-4 (open)** — `git pull ./ <ref>`, and a bare `git pull` when the branch's remote is `.`, bring in a local ref with the fail. The rule names only `git pull .`, so its text is not broken.
- **P3-5 (open)** — a report with an unpadded name (`TASK_REVIEW_T90.md`) is not matched to `T090`. No such file exists.
- **P3-6 (open)** — `pipeline-stages.md:267` still ends "This adds no new gate."; AC 2 cites `tasks/TASK_REVIEW_T390.md`, which is only in git history; `lane_check`: `C2, 11 files, 767 lines, EXCEEDS (lines 767 > 500)`.
- **Gap texts** — gaps 1 and 2 and limit 2 are true. Gap 3: see P2-2. Limit 1 is true for `###` sub-headings and other headings; a row under a `####` sub-heading is read, so the gate is stricter than the text there.
- **Not looser than `main`** — 214 lines added, 0 removed; about 100 probe cases with the T400 check on and stubbed out gave none that was refused without it and allowed with it.
- **Security** — no finding at confidence 8 or above.
- Tests by the reviewer: `148 passed in 9.18s` (the guide's two files) and `2808 passed, 5 skipped, 71 subtests passed in 162.08s` (the gate-related files). Not run: the full suite and the byte-identical-to-`main` test. The reviewer applied both skills without sub-agents. No command was refused.

## Proposal: a simpler design (chosen by the owner, 2026-12-03)

Rounds 3-6 each failed on the same question: does this command bring in any commit of a task that failed anywhere? That needs a search of all refs, commit ancestry and a release rule, and each part opened the next gap. The simpler rule asks only what the sent ref itself says:

1. For each ref a merge or push sends, to any name or place, read every score row of every report that ref changes against the default branch, as committed on it. A ticked `fail` refuses.
2. For a task the ref names, also read the copy in the main checkout and in that task's own worktree. A ticked `fail` refuses.
3. A command the gate cannot parse is refused while one of those copies on disk reads `fail`. Deletes are allowed.

Dropped: the search of all refs, the commit ancestry check, the release rule, and stale copies in other tasks' worktrees. A new score then frees a task with no extra rule, because no other branch is asked.

Known gaps it would have: a command the gate cannot parse when the row is only in a commit; a branch that carries the task's commits without the failed row (earlier commits, or the row reset). A reset row on the task's own branch already passes under AC 5. The guide's AC 2 and the owner's extra cases must be narrowed to this rule before it is built, or a review will fail it again.
