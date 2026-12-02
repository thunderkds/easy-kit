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
Checks: tests `python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/test_t400_gate_score_any_column.py .claude/hooks/tests/test_t390_failed_score_closeout.py -q -p no:cacheprovider` — see Evidence; reviews `code-review` (this session) no P0/P1; `security-review` (this session) no finding at confidence ≥ 8; `Reviewer: T400` round 1 PASS at `99f8e2b6`, round 2 PASS at `f409faa9` (code-review and security-review checklists applied by hand: the reviewer had no Skill tool); real run `python3 <scratchpad>/probe.py <worktree>` (the hook as its own process on a scratch clone) — printed `BLOCK (T400)` for `git merge --no-ff feat/t990-probe` and `git push origin feat/t990-probe` with a `☑ fail` in the second score row of a Done task, and no T400 line with that row unticked or for `git merge chore/none` (auto-checked, not /verify)
Memory: nothing new
Not done: merge (yours); auto verify: not started — `stop_auto_verify.py --start` refuses from a linked worktree and needs main's board row in Ready for Review (memory: worktree-session-cannot-admin-merge), /verify (yours); owner sign-off for AC 6 (yours)

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t400_gate_score_any_column.py` (45 tests, AC 1-6). At `f409faa9`: `python3 -B -m pytest .claude/hooks/tests/test_t400_gate_score_any_column.py .claude/hooks/tests/test_merge_gate_companion_rows.py .claude/hooks/tests/test_t390_failed_score_closeout.py .claude/hooks/tests/test_t380_parked_ticket.py -q -p no:cacheprovider` gave `200 passed in 13.29s`. The new file on `main`'s gate: `33 failed, 11 passed in 1.22s` (the 11 are the must-not-refuse cases) |
| Verification command run | ☑ pass | the guide command at `ef5b115e`: `1 failed, 65 passed` before the four pinned tests were repointed; after: `124 passed in 5.02s` with the companion-rows file; reviewer round 2 at `f409faa9`: 5 files `243 passed` |
| Negative cases hold | ☑ pass | AC 5: `☑ pass`, `☑ passed`, `☑ N/A`, blank, template, a fail in Notes only, no score row, no review file, a merge of an unrelated branch, `git merge main` from the task worktree (T401), `git merge --abort`: no T400 line (`test_ac5_*`) |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `main...f409faa9`: `parked_blockers`, `_parked_ref_blockers`, the new `failed_score_*` readers, `main()` order; T380 tests unchanged and passing |
| Full smoke suite still green (no regression) | ☑ pass | `python3 -B -m pytest .claude/hooks/tests tests -q -p no:cacheprovider`, branch and `main` clones side by side, 2026-12-02: branch `6 failed, 9466 passed, 7 skipped` in 637.40s; `main` `3 failed, 9422 passed, 7 skipped` in 650.31s. Branch-only: one repointed in `bb0074cd` (passes), one doc test that ran mid-edit (passes on rerun), and two fork-point tripwires (`test_t324…byte_identical_to_main`, `test_t356…no_hook_or_settings_change`) that fail on any hook branch and pass after the merge |
| **Companion score (easy-verifier)** | ☑ N/A | not run in this session: the `score` skill is optional |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: a hook change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI |

---

## Demonstration

**BEFORE**: `main`'s gate (`5a3fd19b`), the new test file copied into a scratch worktree of `main`, 2026-12-02: `33 failed, 11 passed in 1.22s` — e.g. a merge of a Done task's branch whose review file reads `☑ fail` was allowed. Captured after the first implementation commit, against the unchanged base code.

**AFTER**: the same file at `f409faa9`: `45 passed`; the real hook on a scratch clone printed `T990 has a Companion score row marked ☑ fail on feat/t990-probe: it may not be merged or pushed …` for the merge and the push.

**DELTA**: a task whose Companion score row reads `☑ fail` can no longer be merged or pushed by an agent command, whatever column its board row is in and whichever row or copy holds the fail.

**WITNESS**: Supervisor session 2026-12-02 and two fresh-context `Reviewer: T400` spawns (rounds 1-2), from the trace in `memory/event-trace/T400.jsonl`.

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
