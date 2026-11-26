# TASK_REVIEW — T369

<!-- The reviewer's Evidence, Demonstration and Findings go above `## Auto decisions`. -->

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
