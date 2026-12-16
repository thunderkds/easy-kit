# 0012. Stage 3 keeps `craft-spawn-prompt` + `Agent()` for parallel tasks; no dynamic workflow

**Status**: Accepted
**Date**: 2026-12-16
**Deciders**: the owner (T426 batch plan: upgrades 3-5 "only if their checks come out in favour"; "yes, summary 3 of tickets and run in this session"), Supervisor (spike run and verdict)
**Related**: T416 (this spike) · Easy Kit upgrade plan, upgrade 3, tests C1-C7 · T341 / DDR-0011 (reviewer record) · T148 (trace chain) · `pre_agent_validate_guide.py`, `post_tool_trace.py`, `pre_agent_step_limit.py`, `subagent_stop_reviewer_done.py`

---

## Context

Dynamic workflows could replace `craft-spawn-prompt` plus background `Agent()` calls for the "2+
independent tasks" case in Stage 3. The plan's open question: do the kit's hooks fire for workflow
agents? The plan's rule: if any of C1-C4 fails, keep the current path and record why here.

## Spike (2026-12-16, this repo with its hooks on, one workflow of 4 independent agents)

| Check | Probe | Result |
|---|---|---|
| C1 guide check | an agent whose prompt names `T998` and `tasks/TASK_GUIDE_T998.md` (no such guide) | **Fail**: the agent ran (`echo probe-c1-ran`, returned `ran`). `pre_agent_validate_guide.py` is a `PreToolUse` hook on the `Agent` tool; a workflow agent is started without an `Agent` call, so the hook never sees it. |
| C2 trace | every agent's tool calls | **Partial**: `post_tool_trace.py` recorded the calls (e.g. `echo probe-c1-ran`), but in `memory/event-trace/_untagged.jsonl`, not under a task: no spawn record ties the agent to its task. |
| C3 step limit | counter files under `.claude/hooks/.state` | **Fail**: 395 files before and after; no call was counted against a task, so the limit cannot apply. |
| C4 reviewer record | an agent whose prompt starts with the three reviewer lines (`Review alone, from the repo only:`, `Task ID: T997`, `Commit: 948fdfa8…`) | **Fail**: no `memory/event-trace/T997.jsonl`, no `ReviewerDone` record. The merge gate would refuse the merge (C5 cannot pass; C6 holds only by accident). |

## Decision

Rejected. Stage 3 keeps `craft-spawn-prompt` and `Agent()` for parallel tasks and single spawns. No
doctrine line names workflows for ticket work.

## Consequences

- A workflow run in a kit project skips the guide check, the task trace, the step limit and the
  reviewer record. Use workflows only for work that is not a ticket's implementation or review
  (research, read-only sweeps), or start each ticket's agents with `Agent()`.
- The same spike also gave T417 (D2) and T418 (E1, E2) their probe results; those are recorded in
  their own review files.

## Revisit if

Claude Code gives workflow agents an event the kit's hooks can read (a `PreToolUse`-like event per
workflow agent with its prompt, or a `SubagentStop` whose transcript path the reviewer hook can
read), or a workflow can start agents through the `Agent` tool.
