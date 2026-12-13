#!/usr/bin/env python3
"""T413 - report In Progress tasks whose last trace record is an `Interrupt`.

One line per task: `<Txxx> stopped by <user|session|system|unknown> (<reason>) at <timestamp>`.
The `Interrupt` hook (`.claude/hooks/interrupt_trace.py`) writes that record into
`memory/event-trace/<Txxx>.jsonl` of the session's own folder when a person, another session or the
system stops a turn. A session started in the task's worktree writes there, so the task's
worktrees (a branch that names the task, as `dirty_worktrees.py` finds them) are read too; the
latest record by timestamp across those traces decides. A task that worked again after the stop has
a later record, so it is not reported. Read-only; any failure (no board, no git, no trace folder, a
broken line) prints nothing for that task and exits 0, so `wake` never halts.
"""
import json
import os
import re
import subprocess
import sys

BOARD = "PROJECT_KANBAN.md"
TRACE_DIR = os.path.join("memory", "event-trace")
TAIL_BYTES = 65536


def in_progress_ids(board_path):
    ids, inside = [], False
    with open(board_path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#"):
                inside = line.strip().lower().startswith("### in progress")
            elif inside:
                m = re.match(r"\s*-\s*\[.\]\s*\*\*(T\d+)\*\*", line)
                if m and m.group(1) not in ids:
                    ids.append(m.group(1))
    return ids


def last_record(trace_path):
    """The last line of the trace that parses as a JSON object, or None."""
    with open(trace_path, "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - TAIL_BYTES))
        lines = f.read().decode("utf-8", "replace").splitlines()
    for raw in reversed(lines):
        try:
            rec = json.loads(raw)
        except ValueError:
            continue
        if isinstance(rec, dict):
            return rec
    return None


def task_worktrees():
    """{task ID: [worktree paths]} for linked worktrees whose branch names a task (`feat/t413-x`)."""
    try:
        out = subprocess.run(["git", "worktree", "list", "--porcelain"], capture_output=True,
                             text=True, check=True, timeout=10).stdout
    except Exception:
        return {}
    found = {}
    for block in out.strip().split("\n\n")[1:]:  # the first entry is the main worktree
        info = dict(line.partition(" ")[::2] for line in block.splitlines())
        path, branch = info.get("worktree", ""), info.get("branch", "")
        if "prunable" in info or not branch or not os.path.isdir(path):
            continue
        for task in re.findall(r"(?<![A-Za-z0-9])t(\d{3,})(?![0-9])", branch, re.I):
            found.setdefault(f"T{task}", []).append(path)
    return found


def latest_record(paths):
    """The last record of each readable trace, the one with the latest timestamp."""
    best = None
    for path in paths:
        try:
            rec = last_record(path)
        except Exception:
            continue
        if rec and (best is None or str(rec.get("timestamp", "")) > str(best.get("timestamp", ""))):
            best = rec
    return best


def clean(value, default):
    return value if isinstance(value, str) and re.fullmatch(r"[\w:.+-]{1,64}", value) else default


def main():
    try:
        ids = in_progress_ids(BOARD)
    except Exception:
        return
    trees = task_worktrees() if ids else {}
    for task in ids:
        name = f"{task}.jsonl"
        rec = latest_record([os.path.join(TRACE_DIR, name)]
                            + [os.path.join(tree, TRACE_DIR, name) for tree in trees.get(task, [])])
        if not rec or rec.get("event") != "Interrupt":
            continue
        print(f"{task} stopped by {clean(rec.get('stopped_by'), 'unknown')} "
              f"({clean(rec.get('reason'), 'other')}) at {clean(rec.get('timestamp'), '?')}")


if __name__ == "__main__":
    main()
    sys.exit(0)
