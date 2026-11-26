# TASK_REVIEW — T348

> Port of local T327 (`0cd9d7ba`). The reviewer's findings go above `## Auto decisions`; the Supervisor's section follows.

## Auto decisions

Mode: auto
1. T351 and T349 were skipped by the session loop for T348 — RULE: `docs/claude-md/tracks.md:964` "A ticket is ready when it is in Todo, every `Depends on` task is Done, and it is not claimed by another live session"; T351 needs a release repo and a CI push secret the Supervisor does not have (`docs/claude-md/tracks.md § Stops that stay` "a login or secret the Supervisor does not have"), T349's row says "still needs the user's choices on the artifact". T378 (P0) is In Progress, claimed by session `d29c414e` (`.claude/hooks/.state/active_task.d/d29c414e-…`, last commit `4d648091` 2026-11-26 14:59 +0700).
2. The design (cap 3, serial merges, a stop pauses only its ticket, the session report) is ported unchanged, not reopened — FACT: `tasks/TASK_GUIDE_T348.md § Requirement` "Design decisions (settled by the user 2026-11-16 …; not reopened by the port)".
3. The cap counts held tasks over the T372 onset window (`since`), not the latest tag request (`when`) — DEBATED: option A, all three agree. Advocate 1: A, `since` is never later than `when` so the count can only go up (fail closed), `.claude/hooks/pre_bash_block_unsafe_merge.py:2823 "since = onset[1] if onset is not None and onset[0] == tag and onset[1] <= when else when"`; Advocate 2: A, main already passed `since` to `_session_holds`, the same window as the start checks, `docs/claude-md/tracks.md:987 "Its row stays In Progress, so it still counts toward the 3."`; Advocate 3: A, the smaller change: with `when`, a repeated "continue the next tasks [admin]" would refuse an earlier loop task's merge again (the T372 regression) and drop held tasks from the count, `docs/claude-md/tracks.md:1029 "A later request with the same tag (for example a reply that only mentions `[admin]`) does not move it"`
4. `### Session tags` stays below `### Admin tag` (T327 had moved it); the doctrine test helper finds the heading line — RULE: `AGENTS.md § Karpathy Engineering Principles` "Surgical Changes … Touch only code required by the task".
5. Ported tests and labels renamed T327 → T348 on added lines only — FACT: `PROJECT_KANBAN.md` T348 row "renumbered 2026-11-24 — upstream T327 is a different task"; main's `(T327)` cleanup references stay.
6. `test_agent_guide_dedup.py` `T070_BASELINE_REF` repointed `7863a113` → `53319367`, not deleted — RULE: `.claude/hooks/tests/test_agent_guide_dedup.py:152 "Repointed, NOT deleted."`
Checks: (to fill) Verification Command `111 passed in 6.13s` at `60a7a770`; full suite vs `main` running (auto-checked, not /verify)
Memory: (to fill after the merge)
Not done: merge (admin: after the auto verify pass); auto verify: not started
