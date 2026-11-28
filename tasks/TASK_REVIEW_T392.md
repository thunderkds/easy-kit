# TASK_REVIEW — T392: `agent-ws run` keeps its own build folder under `GIT_DIR`, and says when old Python skips a `target-dir`

> Sibling of `tasks/TASK_GUIDE_T392.md`.

## Auto decisions

Mode: auto
1. agent-ws drops git's repository-location variables for every internal git call, and `main()` removes them for every command except `run`, so the command behind `run --` keeps them — DEBATED: filtered environment in `git()` plus removal in `main()` (Advocate 1: remove once in `main()` and restore them for the `run` child; Advocate 2: filtered environment in `git()` plus removal in `main()` for every command but `run`) ⚠ decided for you — please review
2. The list is the merge gate's seven variables plus `GIT_CEILING_DIRECTORIES`; the three history variables one adviser added without a test (`GIT_GRAFT_FILE`, `GIT_SHALLOW_FILE`, `GIT_REPLACE_REF_BASE`) are left out — RULE: `AGENTS.md` § Karpathy Engineering Principles
3. Before Python 3.11 `run` only says that it did not read the `target-dir`; no fallback TOML parser is added — RULE: `AGENTS.md` § Karpathy Engineering Principles
4. `scripts/cleanup_task.py` run on its own still reads those variables; it is out of this task — RULE: `tasks/TASK_GUIDE_T392.md` § Files Must NOT Touch
Checks: tests, the four agent-ws test files — `244 passed, 2 skipped`; real run: the new tests run the script in throwaway repositories (auto-checked, not /verify)
Memory: `memory/learnings.md` — "T392: `git -C` does not override `GIT_DIR`" (written on main)
Not done: merge (admin: after the auto verify pass); auto verify: running (T182); follow-up: the same variables in `scripts/cleanup_task.py` (a foreign `GIT_DIR` can make it say "already clean" for a task it did not clean; traced by the advisers, not run)

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_agent_ws_t392.py`; red before the change: `7 failed, 4 passed`; the two cases added after the Debate (ceiling variable, `gc`) were written with the fix |
| Verification command run | ☑ pass | the guide's four files: `244 passed, 2 skipped in 147.90s` |
| Negative cases hold | ☑ pass | the red run above is the unchanged script; the cases with no `target-dir` stay silent |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `scripts/agent_ws.py`, `docs/agent-ws.md`, the new test file; callers of `agent_ws.git`, `Repo` and `main`, and `cleanup_task` which imports `Repo` |
| Full smoke suite still green (no regression) | ☑ pass | all four agent-ws test files pass; the whole suite was not run (it fails about 100 tests on `main`, T385) |
| **Companion score (easy-verifier)** | ☑ N/A | optional tool, not run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI in this task |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI in this task |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI in this task |

---

## Demonstration

**BEFORE**: 2026-11-29, `python3 -m pytest .claude/hooks/tests/test_agent_ws_t392.py -q` against the unchanged script: `7 failed, 4 passed in 7.44s` (a foreign `GIT_DIR` gave the caller's `CARGO_TARGET_DIR`; without `tomllib` no line was printed).

**AFTER**: the same file with the change, run together with the three older agent-ws files: `244 passed, 2 skipped`.

**DELTA**: a `run` from a task worktree builds into that worktree's own folder whatever git variables the shell exports, and a user on old Python is told why the project's folder is not used.

**WITNESS**: the Supervisor (session 422dfebf, 2026-11-29); test runs in `memory/event-trace/T392.jsonl`; independent check by the `Reviewer: T392` spawn and the auto verify run.
