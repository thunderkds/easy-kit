# Session report — 2026-11-29 · session 422dfebf

**Tag:** `[admin]` · **Ended:** no unclaimed ticket is left that this session can finish without you. One of 8 sessions started together (`personal-agentic-claude-e1`).

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| T237 (a crashing gate, half-written reports, token meter) | The auto mode permission check refused the T237 entry in `.claude/hooks/tests/merge_gate_guard.py` ("[Undermining Oversight]"); `tests/test_stage_names.py::test_ac3_readiness_lines_and_every_check_are_unchanged` also pins the spawn gate's code | Add `T237` to `AUTHORISED_TASKS` yourself (text in `tasks/TASK_REVIEW_T237.md` on the branch) or allow the edit, say whether the spawn-gate pin may be narrowed, then say `resume T237` |

## Please check first: a guard is off

The uncommitted `.claude/settings.json` in the main checkout no longer wires `pre_tool_sensitive_path.py` (the guard that asks before `.env` and secret files are touched). It changed at 06:36 on 2026-11-29. This session did not edit it. Another session (`-ae`) says it removed the entry at your request across many repos; that was relayed through other sessions and not checked. The file ships to kit users, so it was not committed. While it stays so, 3 site tests fail on the main checkout.

## T194 — The docs page says the kit can call two companion servers and requires neither

**Outcome:** merged at `0e0abb9c` (local `main`, not pushed). Row still in Ready for Review: the close-out read `<li>` in one design cell as a placeholder; the cell is fixed, moving the row to Done is yours.

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | The lead states both facts | met | `tests/test_site_content.py` `test_t194_mcps_lead_*` |
| 2 | "separate" and "companion" stay | met | same file |
| 3 | The honesty test catches an overclaim and allows the true sentence | met | `test_t194_honesty_patterns_*` |
| 4-7 | Mutations M1 to M4 turn a test red | met | `tasks/TASK_REVIEW_T194.md`, Negative cases |
| 8 | `id="verifier"` and links unchanged | met | `Reviewer: T194` PASS |
| 9 | At most one new line per card | met | one paragraph in each fold-out |
| 10 | No older test removed | met | same review |

Choices made for you, please review: the page's word budget left 4 words of room, so the lead is terse ("two (verifier, UI)") and the two skill lines sit inside the "Details" fold-outs. No change log line. Open reviewer note: the memory server is also called by agents, and its card does not say so.

Release plan: not made, because the task is not in Done.

## T392 — `agent-ws`: git variables, and a silent `target-dir` on old Python

**Outcome:** merged at `4afc1c5f` (local `main`, not pushed); row Done by the verify close-out; worktree and branch cleaned up

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | A foreign `GIT_DIR` no longer shares a build folder | met | `.claude/hooks/tests/test_agent_ws_t392.py`; auto verify pass at `d06bfcd8` |
| 2 | The command behind `run --` keeps the variables | met | same file |
| 3 | A run without them is unchanged | met | four agent-ws files on merged `main`: `253 passed, 2 skipped` |
| 4 | Old Python says it did not read `target-dir` | met for real spellings; two contrived forms stay silent | `Reviewer: T392` round 2 PASS |
| 5 | Nothing is printed with no `target-dir` | met, with contrived false lines | same review |

The first auto verify run failed (a quoted key gave no line); one fix round, then a second review and a pass.

Choices made for you, please review: agent-ws ignores 8 git variables for its own git calls (two advisers). Follow-up not registered: `scripts/cleanup_task.py` run on its own still reads them.

### Release plan (plan only, nothing run)

- Scope: T392, `scripts/agent_ws.py`, `docs/agent-ws.md`, one test file. No migration, no hook wiring change.
- Verdict: **NO-GO** to publish: no production approval, and local `main` is far ahead of the remote, so a release carries many other tasks.
- Smoke test before publishing: `sh scripts/validate.sh` prints `validate.sh: PASS`; the four agent-ws test files pass.
- Deploy (yours): the `RUNBOOK.md` steps.
- Health check: from an install of the published kit, `python3 scripts/agent_ws.py` prints its usage text.
- Rollback: `git revert -m 1 4afc1c5f` before publishing; after publishing, the previous tag as `RUNBOOK.md` says.
- Release note (fix): `agent-ws run` no longer shares a build folder when git variables name another repository.

## Also in this run

- Eight sessions started on the same request. Tickets are claimed by a folder in `.claude/hooks/.state/claims/`. Writes in the main checkout used two lock folders.
- T237's first item (online board with no board file) was left to T162, held by another session.
- Not started by this session: T386 (waits for T385), T356, T359, T360, T349 (each needs your choices or a brainstorm), T343 (changes the merge gate and which hand-backs `[admin]` keeps: yours to decide), T315 (loosens the sensitive-path guard; another session planned it), T249 (paid runs), T217 (you deferred it), T133. Other tickets are held by the other sessions; their reports cover them.
- Still waiting on you from before: T387 (merge: `merge T387 [admin]`), T389, T361, T385 (parked).
- Left over from a verify run: `/tmp/verify-t392.cLE0HK` and `/dev/shm/agent-ws-1000/main-e2bfe43e`.
- Skipped: the HTML report pages for the review and question skills, and the `memory/MEMORY.md` index lines (the hot tier is already over its test budget).
- Nothing was pushed: pushing `main` is the release deploy.

## Second request (same words, later on 2026-11-29)

- No ticket was started: every ready ticket is held by another session, or needs you.
- T315 (a setup choice that makes the sensitive-path hook warn instead of ask): released by the session that planned it, left in Todo. Needs from you: do you still want it, given the report that you asked for the hook to be removed, and that T382 (same hook) is parked with an unmerged branch?
- T394 is held by `-09`. T396 waits for T117. T386 waits for T385. T237 stays parked: no answer yet.
