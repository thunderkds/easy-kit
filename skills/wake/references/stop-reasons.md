# wake: why an In Progress task stopped (T413)

`scripts/stop_reasons.py` prints one line per In Progress task whose last trace record in
`memory/event-trace/<ID>.jsonl` is an `Interrupt`:

```
T413 stopped by session (stop) at 2026-12-12T10:05:00+00:00
```

`.claude/hooks/interrupt_trace.py` writes that record on Claude Code's `Interrupt` hook event.
`stopped_by` is the event's `source`:

- `user`: a person stopped the turn, or the request did not say who sent it;
- `session`: Claude in another session stopped it;
- `system`: a hook, a permission check or the service stopped it;
- `unknown`: the event named none of these.

The word in brackets is the event's `reason`: `stop`, `permission_denied`, `rewind` or `other`.

The script reads the task's trace in this checkout and in each worktree whose branch names the task
(a session started in a worktree writes its trace there). The latest record by timestamp decides:
a task that ran again after the stop has a later record, so it is not listed. Emit each line
under In-Flight Work, prefixed `⚠ stopped:`. Before relaunching the task, check whether the person
or session that stopped it meant it to stay stopped. Omit the lines when the script printed nothing
or failed.
