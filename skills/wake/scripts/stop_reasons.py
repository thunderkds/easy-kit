#!/usr/bin/env python3
"""T413 - report In Progress tasks whose last trace record is an `Interrupt`.

One line per task: `<Txxx> stopped by <user|session|system|unknown> (<reason>) at <timestamp>`.
The `Interrupt` hook (`.claude/hooks/interrupt_trace.py`) writes that record into
`memory/event-trace/<Txxx>.jsonl` when a person, another session or the system stops a turn. A task
that worked again after the stop has a later record, so it is not reported. Read-only; any failure
(no board, no trace folder, a broken line) prints nothing for that task and exits 0, so `wake` never
halts.
"""
import json
import os
import re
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


def clean(value, default):
    return value if isinstance(value, str) and re.fullmatch(r"[\w:.+-]{1,64}", value) else default


def main():
    try:
        ids = in_progress_ids(BOARD)
    except Exception:
        return
    for task in ids:
        try:
            rec = last_record(os.path.join(TRACE_DIR, f"{task}.jsonl"))
        except Exception:
            continue
        if not rec or rec.get("event") != "Interrupt":
            continue
        print(f"{task} stopped by {clean(rec.get('stopped_by'), 'unknown')} "
              f"({clean(rec.get('reason'), 'other')}) at {clean(rec.get('timestamp'), '?')}")


if __name__ == "__main__":
    main()
    sys.exit(0)
