# TASK_REVIEW — T369

**Reviewer**: fresh-context reviewer, 2026-11-26, commit `a60d239232c75897c72fd045da63ba36a01f0338` (branch `fix/t369-stable-repo-slug`), diff `main...a60d2392`.
**Verdict**: PASS — P0 0, P1 0, P2 1, P3 4.
**Method**: the `Skill` tool was not available in this reviewer context, so the code-review and security-review criteria were applied by hand to the diff and its callers (`trace_chain.py`, `verify_record.py`, `post_tool_trace.py`, `subagent_stop_reviewer_done.py`, `pre_tool_sensitive_path.py`, `scripts/verify_trace.py`). No code was changed. The real `~/.claude/harness-anchors` folder was not listed or read; every run used `CLAUDE_TRACE_ANCHOR_DIR` or a temp `HOME`.

## Findings

| # | Sev | Finding | Where |
|---|-----|---------|-------|
| 1 | P2 | **Three of the four pin writers are untested.** Only `write_record` is covered (AC2). Mutation: delete the `pin_slug(ROOT)` line in `post_tool_trace.py` and `subagent_stop_reviewer_done.py`, and the `pin_slug(root)` line in `pre_tool_sensitive_path.py`: the new test file, `test_trace_chain.py`, `test_t371_admin_approval.py`, `test_t376_admin_state_folder.py`, `test_t377_ticket_tag.py` and `test_t341_reviewer_done.py` all stay green (`107 passed, 74 subtests passed`). So the trace anchor write (the tamper-evidence record) could silently stop pinning, and the bug would return for anchors. Requirement item 3 names all four writers. Fix: one test per hook that runs it with a temp `CLAUDE_TRACE_ANCHOR_DIR` and asserts a pin file exists. Not a merge blocker: the code is correct today. | `.claude/hooks/tests/test_t369_stable_slug.py` |
| 2 | P3 | `_read_pin` opens the pin with `O_RDONLY | O_NOFOLLOW` and no `O_NONBLOCK`. A FIFO at the pin path blocks `repo_slug` (a reader that every hook calls) until a writer opens it. Probe: `timeout 5` returned 124. Needs write access to the anchors base, which `.claude/settings.json` denies to agents, so it is hardening only. Fix: add `os.O_NONBLOCK` to the open flags (the `S_ISREG` check already rejects it after). | `trace_chain.py` `_read_pin` |
| 3 | P3 | Edge-case line "a symlinked `CLAUDE_PROJECT_DIR` and the real path share a pin" holds only for the key. If the link name differs from the real basename, the pin value (`realrepo-…`) fails the basename prefix check for the link path, so the link path uses the formula and moves with a remote change. Probe: after `set-url`, real path kept `realrepo-bb82030d`, the link gave `linkrepo-6ca202c8`. Safe (falls back to today's behavior, no regression) and untested. Say so in the guide, or test it. | `trace_chain.py` `_read_pin` |
| 4 | P3 | Pin window: readers never pin, so until the first record write after the upgrade, an `origin` change still moves the slug, and the first write then pins the changed value. Same as today's behavior, and `post_tool_trace.py` runs on every tool call, so the window is short. Already in the guide's Cut list (no SessionStart pin). Noted only. | design |
| 5 | P3 | An invalid pin is never repaired (by design, AC4). A bad pin (planted link, wrong form) turns the stability off for that checkout with no warning. Same failure mode as before T369. Noted only. | design |

Checked and sound: pin value validated by `<safe basename>-(<8 hex>|noremote)` `fullmatch` after `strip()` (no `/`, `..` or newline can pass); `O_NOFOLLOW` + `S_ISREG` + 256-byte cap on read; pin made `0600` in a `0700` folder, linked into place with `os.link` (30 threads raced: one pin, no `.tmp` left, mode `0o600`); a dangling-link pin is kept and ignored; `pin_slug` swallows `OSError` only after `lexists` and the temp file is always unlinked; relative base writes nothing; `log_admin_approval` still raises on its own failures (pin failure does not turn an approval into a silent pass); the pin lives under the folder that `.claude/settings.json` already denies (`Edit(~/.claude/harness-anchors/**)`, `Bash(*harness-anchors*)`); no migration, so every existing anchor, verify record and admin log path is unchanged; `scripts/verify_trace.py` and the merge gate read through `anchor_path` / `repo_slug`, so they see the pin without a change; `test_trace_chain.py`'s `anchor_files` skips `pins` (diff of 2 lines, matches the pre-flight edge case). No stale slug text in `docs/claude-md/tracks.md` (lines 654, 955 only say `<repo slug>`); the `trace_chain.py` docstring was updated.

Test-run note for the Supervisor: the Auto decisions section carries a `Paused:` line appended by a hook (uncommitted when this review started): decision 4 names Advocates 1, 2, 3 but the check counted 2. That is the Supervisor's section; this review did not edit it.

## Evidence

| Check | Command (run in `/home/hungnguyenhuu/workspace/pets/wt-t369` unless noted) | Result |
|-------|------|--------|
| Guide Verification Command | `CLAUDE_TRACE_ANCHOR_DIR=<temp> HOME=<temp> python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t369_stable_slug.py .claude/hooks/tests/test_trace_chain.py .claude/hooks/tests/test_t377_ticket_tag.py .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t371_admin_approval.py .claude/hooks/tests/test_t317_fix_round.py tests/test_auto_verify.py` | `353 passed, 74 subtests passed in 115.06s` (no flake of the t203 test this run) |
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t369_stable_slug.py`, 19 tests (AC1 x4, AC2, AC3, AC4 x7, AC5, AC6 x2, one per writer hook x3): round 2 `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t369_stable_slug.py` `19 passed in 0.76s`; guide Verification Command `392 passed, 74 subtests passed in 108.58s`; AC7 = the older suites in the same command pass unchanged |
| Full suite, branch | `HOME=<temp A> python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests` | `100 failed, 8287 passed, 7 skipped, 384 subtests passed in 551.46s` |
| Full suite, clean detached worktree of `main` @ `3873305b` | same command, `HOME=<temp B>` | `100 failed, 8272 passed, 7 skipped, 384 subtests passed in 553.01s` |
| Compare sorted FAILED lists | `diff` of the two sorted `FAILED` lists (test ids, text after ` - ` removed) | `IDENTICAL` (100 = 100); the branch passes 15 more tests = the new file |
| Re-run of the 10 failing files with the real `HOME` (the temp `HOME` made `rustup` and similar tools fail, so 100 was inflated) | `CLAUDE_TRACE_ANCHOR_DIR=<temp> python3 -m pytest -q -p no:cacheprovider <the 10 files>` on branch and on main | branch `8 failed, 348 passed, 2 skipped in 44.90s`; main `8 failed, 348 passed, 2 skipped in 44.50s`; the two sorted FAILED lists are `IDENTICAL`. The 8 are `test_memory_channel_and_budget.py` x4, `test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate`, `test_token_audit_format.py::test_memory_md_hot_tier_stays_within_char_budget`, `test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, `test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load`; all fail on `main` too (pre-existing, not T369) |
| No pin or anchor leaks to the home folder from the suite | `find <temp HOME A> <temp HOME B> -name pins -o -name '*.anchors'` after the full runs | no output: the suite writes no pin to a default anchors base |
| Mutation: remove 3 of 4 `pin_slug` lines | scratch copy of `a60d2392` with the lines in `post_tool_trace.py`, `subagent_stop_reviewer_done.py`, `pre_tool_sensitive_path.py` deleted; run the T369, trace_chain, t371, t376, t377, t341 tests | `107 passed, 74 subtests passed`: mutation survives (finding 1) |
| Probes (finding 2, 3, race, modes) | `python3 -I` script in the scratchpad, `CLAUDE_TRACE_ANCHOR_DIR` temp | see findings; race: 30 threads, 1 pin, 0 `.tmp`; pins folder `0o700`, pin file `0o600` |
| verify | ☑ pass | auto-run by hook, session 3f091aff-e5b0-41fa-93fc-f38550b6f332, commit c9079d5f8898491230c50563c4f9b00a0115081b, log .claude/verify-runs/T369-c9079d5f8898.log — pass |
| **Companion score (easy-verifier)** | ☑ N/A | Not run. |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No UI: a hook library and its callers. |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | No UI. |
| **UI: Responsiveness at target viewports** | ☑ N/A | No UI. |

## Demonstration

- **BEFORE** (the new test file on `main`'s code, clean detached worktree of `main`, file copied in from `a60d2392`): `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t369_stable_slug.py` gives `13 failed, 2 passed in 0.16s`. 12 fail with `AttributeError: module 'trace_chain' has no attribute 'pin_slug'`; the behavior test `test_ac2_a_verify_record_survives_a_remote_rename` fails with `assert (None is not None)` (the record written before `git remote rename origin up` cannot be read after it). The 2 that pass are the reader-only test (AC3) and the linked-pin test, which hold trivially when there is no pin.
- **AFTER** (branch `a60d2392`): the same file passes, 15 of 15 (inside the `353 passed` above).
- **DELTA**: a remote rename, removal, add or re-point no longer hides earlier verify passes and trace anchors, once the first record write has pinned the slug.
- **WITNESS**: the reviewer run, 2026-11-26, a fresh context that did not write the code. The Supervisor's own red run came first, at 2026-11-26T04:49:10Z, before commit `a60d2392` existed: `13 failed, 2 passed in 0.18s`, with `test_ac2_a_verify_record_survives_a_remote_rename` failing on `assert (None is not None)`.

**Verdict line**: PASS — P0 0 / P1 0 / P2 1 / P3 4

## Round 2

**Reviewer**: fresh-context reviewer, 2026-11-26, commit `ea8470b7bac53e87fba54269f913e7d8664a8704`, diff `main...ea8470b7` (the fix round itself is `ac2ca09d..ea8470b7`: 1 line of `trace_chain.py`, 38 lines of tests, two guide and review text edits).
**Verdict**: PASS — P0 0, P1 0, P2 0, P3 2 (new). Round 1 P2-1, P3-1 and P3-2 are fixed. Round 1 P3-3 and P3-4 stay as noted (design, no code change, as the author decided).
**Method**: the `Skill` tool is not available in this reviewer context, so the code-review and security-review criteria were applied by hand to the whole diff and its callers, as in round 1. No code was changed. `~/.claude/harness-anchors` was not listed or read; every run used `CLAUDE_TRACE_ANCHOR_DIR` or a temp `HOME`.

### Round 1 findings, re-checked

| Round 1 | Status | How checked |
|---------|--------|-------------|
| P2-1 untested writers | Fixed | Mutation on a scratch copy of `ea8470b7`: delete each `pin_slug` line in turn and run `test_t369_stable_slug.py`. `post_tool_trace.py` gives `1 failed, 18 passed` (`test_p2_the_trace_hook_pins_the_slug`); `subagent_stop_reviewer_done.py` gives `1 failed, 18 passed` (`test_p2_the_reviewer_done_hook_pins_the_slug`); `pre_tool_sensitive_path.py` gives `1 failed, 18 passed` (`AdminLogPins::test_p2_the_admin_log_write_pins_the_slug`); `lib/verify_record.py` gives `1 failed, 18 passed` (`test_ac2_a_verify_record_survives_a_remote_rename`). Each of the four writers now has a test that dies when its line goes. |
| P3-1 FIFO hang | Fixed | `_read_pin` now opens with `O_NONBLOCK`; the `S_ISREG` check rejects the FIFO. With the flag removed (mutation), `test_ac4_a_fifo_pin_does_not_hang_the_reader` does not finish: `timeout 15` returned 124. So the test guards the fix (see R2-1). |
| P3-2 symlink edge line | Fixed | The guide edge-case line now says a symlinked root with another name falls back to the formula. Matches the probe in round 1. |
| P3-3, P3-4 | Open, noted only | Unchanged: both are in the guide (Cut list, AC 4). |

### New findings

| # | Sev | Finding | Where |
|---|-----|---------|-------|
| R2-1 | P3 | The FIFO test fails by hanging, not by failing: it has no timeout, so a regression stalls the whole run until CI kills it. The result is still red (killed), and the guard works. Fix if wanted: run the read in a thread or subprocess with a short join/timeout. | `test_t369_stable_slug.py::test_ac4_a_fifo_pin_does_not_hang_the_reader` |
| R2-2 | P3 | The new test file imports three other test modules (`test_t341_reviewer_done`, `test_t371_admin_approval`, `test_trace_chain`) at module level, after the first tests, with a `sys.path.insert` (`# noqa: E402`). It couples this file to those helpers (a rename there breaks this file at collect time) and the T371 subclass defines a test inside a class derived from `AdminApproval`. Works today: 19 collected, 19 pass, no extra inherited tests. Style only. | `test_t369_stable_slug.py` lines 163-168 |

Checked and sound (round 2 delta): `os.O_NONBLOCK` on a read-only open of a regular file changes nothing (regular files do not block); a FIFO opens at once and is rejected by `S_ISREG` before any read; a directory at the pin path also fails `S_ISREG`; no write path was touched by the fix round, so the `os.link` write-once logic, the `0600` / `0700` modes, the `lexists` check and the swallow-`OSError`-only rule hold as in round 1. The four `pin_slug` call sites sit before their record write and inside the existing error handling (`_write_anchor`'s `try`; `log_admin_approval` still raises on its own failures). The new tests run hooks with `CLAUDE_TRACE_ANCHOR_DIR` set: with the override removed and a temp `HOME`, the T369 file passes 19 of 19 and leaves no `pins` folder in that home. The deny rules for the anchors base in `.claude/settings.json` still cover the pin folder; `.claude/settings.json` was not touched by the diff.

### Evidence (round 2)

| Check | Command (run in `/home/hungnguyenhuu/workspace/pets/wt-t369`) | Result |
|-------|------|--------|
| Guide Verification Command, with a temp anchors folder | `CLAUDE_TRACE_ANCHOR_DIR=$(mktemp -d) python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t369_stable_slug.py .claude/hooks/tests/test_trace_chain.py .claude/hooks/tests/test_t377_ticket_tag.py .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t371_admin_approval.py .claude/hooks/tests/test_t317_fix_round.py .claude/hooks/tests/test_t341_reviewer_done.py tests/test_auto_verify.py` | `392 passed, 74 subtests passed in 108.58s` (round 1 ran 353 without `test_t341_reviewer_done.py`, which the guide command now includes; the 4 new tests are in this count) |
| New tests cover acceptance criteria | `python3 -m pytest -p no:cacheprovider .claude/hooks/tests/test_t369_stable_slug.py --collect-only -q` | 19 tests: AC1 x4, AC2, AC3, AC4 x7 (six bad-pin cases incl. the FIFO), AC5, AC6 x2, plus 3 writer-hook pin tests; all pass. AC7 = the older suites in the command above pass unchanged |
| Mutation, 4 writers | scratch copy of `ea8470b7` from `git archive`, one `pin_slug(...)  # T369` line deleted per run, then the T369 test file | each run: `1 failed, 18 passed` (names in the table above) |
| Mutation, FIFO flag | same scratch copy, `O_NONBLOCK` removed from the open call, `-k fifo` | `timeout 15` rc 124: the test hangs without the fix |
| No leak to a default home | `env -u CLAUDE_TRACE_ANCHOR_DIR HOME=$(mktemp -d) python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t369_stable_slug.py`, then `find $HOME -name pins` | `19 passed in 0.76s`; `find` printed nothing |
| Full-suite regression | not re-run: the fix round changes 1 line of `trace_chain.py` plus tests, and round 1 showed the branch and `main` with identical failure lists (100 = 100 under a temp `HOME`; 8 = 8 under the real `HOME`) | see round 1 Evidence |

### Demonstration (round 2)

- **BEFORE** (round 1 state, `a60d2392`): deleting the `pin_slug` line in the trace hook, the reviewer-done hook or the admin log left every test green (`107 passed, 74 subtests passed`); a FIFO at the pin path blocked `repo_slug` (`timeout 5` returned 124).
- **AFTER** (`ea8470b7`): each deletion turns one named test red; the FIFO pin is rejected at once and the test passes.
- **DELTA**: the tamper-evidence writers can no longer lose their pin line unseen, and a planted FIFO cannot hang every hook that reads the slug.
- **WITNESS**: this reviewer run, 2026-11-26, a fresh context that did not write the code.

**Verdict line**: PASS — P0 0 / P1 0 / P2 0 / P3 2

## Auto decisions

Mode: auto
1. Took T369 next — the user's request "no need, continue T369 [admin]" (2026-11-26, session 01bd1b32) — RULE: `docs/claude-md/tracks.md` `### Session tags`
2. Track extended — RULE: `AGENTS.md` § Tracks (Risk High, C2; it changes where tamper-evidence records are found)
3. Brainstorming before start, as the board row asks — RULE: `PROJECT_KANBAN.md` § In Progress (T369 row: "Before start: brainstorming")
4. Direction: Option A', a write-once slug pin per checkout keyed by `realpath(root)`, written only by record writers, no migration — DEBATED: Advocate 1: Option A, made write-once (never overwrite or repair a pin) and pinned early; Advocate 2: A' keyed by `realpath(root)`, not the git common dir, because worktrees have their own slug today, and only writers create the pin so readers in tests leave no pin in the real home; Advocate 3: the smallest safe thing, A' keyed by `realpath(root)`, trust a pin only if it matches `<basename>-(<8 hex>|noremote)`, about 20 lines, no change to the readers. All three reject B (root-commit slug: a migration, shallow clones) and C (git config: one `git config` call rewrites it). The Supervisor took A' with Advocate 1's write-once rule and Advocate 2's writers-only rule; Advocate 1's early pin at SessionStart was cut, because the first record write pins (guide Cut list)
5. Ignore and keep an invalid pin, never repair it — RULE: tasks/TASK_GUIDE_T369.md:33 "4. A pin is write-once: it is never overwritten or repaired."
6. `test_trace_chain.py`'s `anchor_files` helper skips the `pins` folder (the pin is not an anchor) — RULE: tasks/TASK_GUIDE_T369.md:113 "- [ ] Pin-test pre-flight: `test_trace_chain.py:143` pins the `-noremote` slug form"
7. `tests/test_auto_verify.py::test_t203_ac3_off_still_runs_a_marked_task[start]` failed in 2 of 4 runs of the Verification Command and passed in every run alone (3 of 3) and in the last 2 full runs (`353 passed`); it waits up to 20 s for a background child — FACT: tests/test_auto_verify.py:48 "WAIT_S = 20"
8. Round 1 fixes in the next commit: P2-1 (one pin test per writer hook: trace, reviewer-done, admin log; each fails when its `pin_slug` line is removed) and P3-1 (`O_NONBLOCK` on the pin read, a FIFO test); P3-2 is a guide edge-case line fix; P3-3 and P3-4 have no code change, because they are already in the guide's Cut list and AC 4 — RULE: skills/code-review/SKILL.md:28 "| **P3** | Style, minor improvement, documentation | Optional |"
9. Left round 2's two P3 notes (R2-1: the FIFO test hangs on a regression instead of failing; R2-2: mid-file imports of three test modules) without a code change, so the reviewed commit stays the merged code — RULE: skills/code-review/SKILL.md:28 "| **P3** | Style, minor improvement, documentation | Optional |"
Checks: tests — red first `13 failed, 2 passed in 0.18s` at 2026-11-26T04:49:10Z (before the change), then `19 passed`; guide Verification Command `392 passed, 74 subtests passed` (Supervisor and Reviewer round 2, `ea8470b7`); full suite: branch and `main` FAILED lists identical (Reviewer round 1, `8 failed, 348 passed` on both for the 10 failing files with the real `HOME`); reviews: `Reviewer: T369` round 1 PASS (P2 1, P3 4), round 2 PASS (P3 2), security review by both rounds, no P0 or P1; auto verify: pass (session 3f091aff-e5b0-41fa-93fc-f38550b6f332)
Memory: memory/decisions.md — T369 entry (hot index not extended: MEMORY.md is over its budget)
Not done: merge and push (admin: after the auto verify pass); auto verify: ☑ pass (session 3f091aff-e5b0-41fa-93fc-f38550b6f332, commit c9079d5f8898491230c50563c4f9b00a0115081b, log .claude/verify-runs/T369-c9079d5f8898.log); round 2 P3 notes R2-1, R2-2 (decision 9)
