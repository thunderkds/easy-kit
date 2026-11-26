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
| New tests cover acceptance criteria | same file `.claude/hooks/tests/test_t369_stable_slug.py` (15 tests: AC1 x4, AC2, AC3, AC4 x6, AC5, AC6 x2) | all 15 pass inside the 353 above; AC7 = the older suites in the same command pass unchanged |
| Full suite, branch | `HOME=<temp A> python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests` | `100 failed, 8287 passed, 7 skipped, 384 subtests passed in 551.46s` |
| Full suite, clean detached worktree of `main` @ `3873305b` | same command, `HOME=<temp B>` | `100 failed, 8272 passed, 7 skipped, 384 subtests passed in 553.01s` |
| Compare sorted FAILED lists | `diff` of the two sorted `FAILED` lists (test ids, text after ` - ` removed) | `IDENTICAL` (100 = 100); the branch passes 15 more tests = the new file |
| Re-run of the 10 failing files with the real `HOME` (the temp `HOME` made `rustup` and similar tools fail, so 100 was inflated) | `CLAUDE_TRACE_ANCHOR_DIR=<temp> python3 -m pytest -q -p no:cacheprovider <the 10 files>` on branch and on main | branch `8 failed, 348 passed, 2 skipped in 44.90s`; main `8 failed, 348 passed, 2 skipped in 44.50s`; the two sorted FAILED lists are `IDENTICAL`. The 8 are `test_memory_channel_and_budget.py` x4, `test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate`, `test_token_audit_format.py::test_memory_md_hot_tier_stays_within_char_budget`, `test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, `test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load`; all fail on `main` too (pre-existing, not T369) |
| No pin or anchor leaks to the home folder from the suite | `find <temp HOME A> <temp HOME B> -name pins -o -name '*.anchors'` after the full runs | no output: the suite writes no pin to a default anchors base |
| Mutation: remove 3 of 4 `pin_slug` lines | scratch copy of `a60d2392` with the lines in `post_tool_trace.py`, `subagent_stop_reviewer_done.py`, `pre_tool_sensitive_path.py` deleted; run the T369, trace_chain, t371, t376, t377, t341 tests | `107 passed, 74 subtests passed`: mutation survives (finding 1) |
| Probes (finding 2, 3, race, modes) | `python3 -I` script in the scratchpad, `CLAUDE_TRACE_ANCHOR_DIR` temp | see findings; race: 30 threads, 1 pin, 0 `.tmp`; pins folder `0o700`, pin file `0o600` |

## Demonstration

- **BEFORE** (the new test file on `main`'s code, clean detached worktree of `main`, file copied in from `a60d2392`): `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t369_stable_slug.py` gives `13 failed, 2 passed in 0.16s`. 12 fail with `AttributeError: module 'trace_chain' has no attribute 'pin_slug'`; the behavior test `test_ac2_a_verify_record_survives_a_remote_rename` fails with `assert (None is not None)` (the record written before `git remote rename origin up` cannot be read after it). The 2 that pass are the reader-only test (AC3) and the linked-pin test, which hold trivially when there is no pin.
- **AFTER** (branch `a60d2392`): the same file passes, 15 of 15 (inside the `353 passed` above).
- **DELTA**: a remote rename, removal, add or re-point no longer hides earlier verify passes and trace anchors, once the first record write has pinned the slug.
- **WITNESS**: the reviewer run, 2026-11-26, a fresh context that did not write the code.

**Verdict line**: PASS — P0 0 / P1 0 / P2 1 / P3 4

## Auto decisions

Mode: auto
1. Took T369 next — the user's request "no need, continue T369 [admin]" (2026-11-26, session 01bd1b32) — RULE: `docs/claude-md/tracks.md` `### Session tags`
2. Track extended — RULE: `AGENTS.md` § Tracks (Risk High, C2; it changes where tamper-evidence records are found)
3. Brainstorming before start, as the board row asks — RULE: `PROJECT_KANBAN.md` § In Progress (T369 row: "Before start: brainstorming")
4. Direction: Option A', a write-once slug pin per checkout keyed by `realpath(root)`, written only by record writers, no migration — DEBATED: Advocate 1: Option A, made write-once (never overwrite or repair a pin) and pinned early; Advocate 2: A' keyed by `realpath(root)`, not the git common dir, because worktrees have their own slug today, and only writers create the pin so readers in tests leave no pin in the real home; Advocate 3 (smallest safe thing): A' keyed by `realpath(root)`, trust a pin only if it matches `<basename>-(<8 hex>|noremote)`, about 20 lines, no change to the readers. All three reject B (root-commit slug: a migration, shallow clones) and C (git config: one `git config` call rewrites it). The Supervisor took A' with Advocate 1's write-once rule and Advocate 2's writers-only rule; Advocate 1's early pin at SessionStart was cut, because the first record write pins (guide Cut list)
5. Ignore and keep an invalid pin, never repair it — RULE: tasks/TASK_GUIDE_T369.md:33 "4. A pin is write-once: it is never overwritten or repaired."
6. `test_trace_chain.py`'s `anchor_files` helper skips the `pins` folder (the pin is not an anchor) — RULE: tasks/TASK_GUIDE_T369.md:113 "- [ ] Pin-test pre-flight: `test_trace_chain.py:143` pins the `-noremote` slug form"
7. `tests/test_auto_verify.py::test_t203_ac3_off_still_runs_a_marked_task[start]` failed in 2 of 4 runs of the Verification Command and passed in every run alone (3 of 3) and in the last 2 full runs (`353 passed`); it waits up to 20 s for a background child — FACT: tests/test_auto_verify.py:48 "WAIT_S = 20"
Memory: memory/decisions.md — T369 entry (hot index not extended: MEMORY.md is over its budget)
Not done: auto verify (after Stage 4); merge and push
Paused: auto-mode check failed — Risk High: decision 4 (`DEBATED`) is a choice — it names 2 Advocates, not exactly 3 — so it must be `DEBATED` with exactly 3 Advocates named; Risk High, but no decision was DEBATED with 3 Advocates [report e1ba5aab87c6]
