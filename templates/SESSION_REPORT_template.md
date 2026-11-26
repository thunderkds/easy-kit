# Session report — <YYYY-MM-DD> · session <session id short>

> One file per session loop run under a session tag (`docs/claude-md/tracks.md` `### Session tags`,
> **Session report**). When the loop ends, the Supervisor copies this template to
> `tasks/SESSION_REPORT_<YYYY-MM-DD>_<session id short>.md` (the first 8 characters of the session id)
> and replaces every <...>. The same text is the Supervisor's last chat message. No hook writes or reads
> this file. Each ticket keeps its own final report.

**Tag:** `<[admin] | [ticket]>` · **Ended:** <no ticket ready and none runs | `[stop]`>

## <ID> — <title>

**Outcome:** <merged at `<sha>` | paused: `<reason>` | verify `<verdict>`>

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | <criterion, as the TASK_GUIDE words it> | <met / not met> | <test name, `path:line` or report row> |

<!-- Repeat the `## <ID> — <title>` section, its Outcome line and its table for each ticket the loop
touched, in the order the loop picked them. -->
