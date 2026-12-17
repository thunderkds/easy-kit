#!/usr/bin/env python3
"""Interrupt hook (T413) — writes an `Interrupt` trace record that names who stopped the turn.

Claude Code fires `Interrupt` when a turn is stopped (hooks reference,
https://code.claude.com/docs/en/hooks). The event carries `source` (`user`: a person, or a request
that does not say who sent it; `session`: Claude in another session; `system`: a hook, a permission
check or the service), `reason` (`stop`, `permission_denied`, `rewind`, `other`) and an optional
`via` (`terminal`, `client`). The hook only observes: Claude Code ignores its output and exit code.

The record (`tool_name` and `event` `Interrupt`, `stopped_by`, `reason`, `via` when given,
`session_id`) goes to `memory/event-trace/<ID>.jsonl` for the task the event resolves to
(`task_context.resolve_task_id`: `CLAUDE_ACTIVE_TASK`, a sub-agent's spawn binding, or the
session's state file), else `_untagged.jsonl`; hash-chained and anchored as `post_tool_trace.py`
appends. A value outside the documented set is written as `unknown` (source) or `other` (reason),
so the trace never holds free text from the event. `skills/wake/scripts/stop_reasons.py` reads the
last record of each In Progress task.

Known limit: a main-session Interrupt with no `CLAUDE_ACTIVE_TASK` and no state file resolves to no
task and goes to `_untagged.jsonl`, which `wake` does not read.

Never raises, always exits 0, prints nothing, and writes nothing for input it cannot read.
"""
import json
import os
import sys
from datetime import datetime, timezone

HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOOKS_DIR, "lib"))
try:
    from project_root import exit_outside_kit_project, project_root
except Exception:  # T232: no helper, no known project to write the trace in
    sys.exit(0)
exit_outside_kit_project()
ROOT = project_root()
TRACE_DIR = os.path.join(ROOT, "memory", "event-trace")
try:
    from task_context import resolve_task_id
    from trace_chain import GENESIS, anchor_path, chain_hash, pin_slug, safe_name
except Exception:  # no attribution or chain code: write nothing rather than an unchained record
    sys.exit(0)
try:
    import fcntl
except Exception:  # not POSIX: appends go unlocked and say so
    fcntl = None

SOURCES = ("user", "session", "system")
REASONS = ("stop", "permission_denied", "rewind", "other")
VIAS = ("terminal", "client")


# --- The append, as `post_tool_trace.py` does it (copied: that module runs `main()` at import) ---

def _lock(f):
    try:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        return True
    except Exception:
        return False


def _last_hash(lines):
    """`hash` of the last chained line, or genesis. A crash-truncated last line is skipped here; the
    verifier reports it as the break."""
    for raw in reversed(lines):
        try:
            rec = json.loads(raw)
        except Exception:
            continue
        if isinstance(rec, dict) and isinstance(rec.get("hash"), str):
            return rec["hash"]
    return GENESIS


def _write_anchor(task_id, line_no, digest):
    try:
        pin_slug(ROOT)  # T369: a writer pins the slug before its first record
        path = anchor_path(ROOT, task_id)
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        with open(path, "a") as f:
            f.write("%s %d %s\n" % (safe_name(task_id, "_untagged"), line_no, digest))
        return True
    except Exception:
        return False


def append_record(trace_path, task_id, record):
    """Append one chained, anchored line under the trace's lock. A failed anchor is marked
    `"anchor": "failed"`, as in `post_tool_trace.py`."""
    with open(trace_path, "a+b") as f:
        if not _lock(f):
            record["lock"] = "failed"
        f.seek(0)
        data = f.read()
        if data and not data.endswith(b"\n"):
            f.write(b"\n")  # end a crash-truncated line; ours starts clean
            data += b"\n"
        lines = data.split(b"\n")[:-1]
        record["prev"] = _last_hash(lines)
        record["hash"] = chain_hash(record)
        if not _write_anchor(task_id, len(lines) + 1, record["hash"]):
            del record["hash"]
            record["anchor"] = "failed"
            record["hash"] = chain_hash(record)
        f.write((json.dumps(record) + "\n").encode("utf-8"))


def _pick(value, allowed, default):
    return value if isinstance(value, str) and value in allowed else default


def main():
    try:
        event = json.load(sys.stdin)
    except Exception:
        return
    if not isinstance(event, dict):
        return
    try:
        task_id = resolve_task_id(event) or "_untagged"
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tool_name": "Interrupt",
            "event": "Interrupt",
            "stopped_by": _pick(event.get("source"), SOURCES, "unknown"),
            "reason": _pick(event.get("reason"), REASONS, "other"),
        }
        via = _pick(event.get("via"), VIAS, None)
        if via:
            record["via"] = via
        session_id = event.get("session_id")
        if isinstance(session_id, str) and len(session_id) <= 128:
            record["session_id"] = session_id
        os.makedirs(TRACE_DIR, exist_ok=True)
        append_record(os.path.join(TRACE_DIR, f"{safe_name(task_id, '_untagged')}.jsonl"),
                      task_id, record)
    except Exception as exc:
        print(f"[hook:interrupt] no trace record written ({type(exc).__name__})", file=sys.stderr)


if __name__ == "__main__":
    main()
    sys.exit(0)
