# TASK_REVIEW — T389: What a merge brings in is the verified code

**Status: parked. This is not a final report.**

## Auto decisions

Mode: auto
Checks: tests `python3 -m pytest .claude/hooks/tests/test_t389_merged_ref.py` against the unchanged gate (`fb9f20c4`, 2026-11-28T15:15:00Z) — 6 failed, 5 passed
Memory: nothing new
Paused: unsure — which rule decides what a merge may bring in?; options: A (judge merged refs and merged sides of a main push, Ready for Review tasks only) / B (A, and judge direct commits on main) / C (A, and tasks already moved to Done but not merged)
Paused: parked — the three advisers disagree on the edges of the rule — needs: reply `T389: A`, `T389: B` or `T389: C` (A is recommended)
Not done: implementation, reviews, auto verify, merge (admin: after the auto verify pass)

## The choice

All three advisers: judge each ref that a merge or `git pull . <ref>` brings in, and each merged side of a default-branch push; refuse one that carries a waiting task's commits and is not verified code; only add refusals. A pass must hand back its commit.

| Point | Advocate 1 | Advocate 2 | Advocate 3 |
|-------|------------|------------|------------|
| Which verified tip may cover a ref | a waiting task, or a task named by a local branch that holds it | a waiting task or a Done task with a confirmed pass | a waiting task only, with every carried commit under it |
| Commits fast-forwarded onto main | known limit | known limit | judge them: only board, tasks and memory files may pass |
| Tasks moved to Done before the merge | accepted only as cover | check them too (says this goes beyond the guide) | known limit |

- **A (recommended):** the shared core, Ready for Review tasks only. Smallest, matches the guide. It misses a fast-forward made outside the gate, and Done tasks.
- **B:** A plus Advocate 3's check of direct commits on main. Catches fast-forwards; more refusals of legitimate pushes.
- **C:** A plus Advocate 2's check of closed-out Done tasks. Covers the auto flow; needs a rule for how long a merged row stays checked.

Rule chosen 2026-11-30 by the owner, typed in session 03dc4356: "T389: rule A, resume it". Not resumed: the fix edits `.claude/hooks/pre_bash_block_unsafe_merge.py`, and the owner then said "Do not edit .claude/settings*.json or .claude/hooks/" (same day). Blocked as 'waiting for the owner: hook change'; the 6 red tests on this branch (`eedd57c9`) are the oracle for rule A.

Found on the way (not fixed): `same_code` runs `git diff --name-only` with rename detection on (`.claude/hooks/lib/verify_record.py:324`); Advocate 2 reads that an older task-named branch with its own committed earlier pass satisfies the committed-row read.

