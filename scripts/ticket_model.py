#!/usr/bin/env python3
"""The model a ticket's own session runs on (T420).

    python3 scripts/ticket_model.py pick --complexity C2 --risk Medium [--override <id>]
    python3 scripts/ticket_model.py of <TASK_GUIDE path | Txxx>
    python3 scripts/ticket_model.py start <TASK_GUIDE path | Txxx>
    python3 scripts/ticket_model.py check <TASK_GUIDE path | Txxx> --running <id>

Default from the labels: C3 or Risk High -> Fable; C2 or Risk Medium -> Opus; else Sonnet.
The ticket's own field wins: `**Model**: `<id>`` in its guide, or `Model: `<id>`` (also the older
`Analysis model: ... (`<id>`)`) in its `PROJECT_KANBAN.md` row. `start` prints the command that
opens a session on the ticket with that model; `check` exits 1 when a session runs on another one.
Exit 2: a bad argument, an unknown model id or an unknown ticket.
"""
import argparse
import os
import re
import sys

FABLE, OPUS, SONNET, HAIKU = "claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"
KNOWN = {FABLE, OPUS, SONNET, HAIKU}
TICKET = re.compile(r"^T\d+$", re.I)
FIELD = re.compile(r"(?:\*\*Model\*\*:|\bModel:|Analysis model:)[^|\n]*?`(claude-[\w.-]+)`")


def default(complexity, risk):
    c, r = complexity.upper(), risk.lower()
    if c == "C3" or r == "high":
        return FABLE
    if c == "C2" or r.startswith("med"):
        return OPUS
    return SONNET


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def known(model):
    if model not in KNOWN:
        fail(f"unknown model id: {model} (known: {', '.join(sorted(KNOWN))})")
    return model


def guide_field(path):
    """(ticket ID from the file name, the guide's Model field or None, its label default or None)."""
    text = open(path, encoding="utf-8").read()
    tid = re.search(r"T\d+", os.path.basename(path))
    if not tid:
        fail(f"{path}: no ticket ID (Txxx) in the file name")
    field = FIELD.search(text)
    c = re.search(r"\*\*Complexity Level\*\*:\s*(C\d)", text)
    r = re.search(r"\*\*Risk Level\*\*:\s*(\w+)", text)
    return (tid.group(0), known(field.group(1)) if field else None,
            default(c.group(1), r.group(1)) if c and r else None)


def from_guide(path):
    tid, field, labels = guide_field(path)
    if not (field or labels):
        fail(f"{path}: no Model field and no Complexity Level or Risk Level line")
    return tid, field or labels


def from_board(tid, board="PROJECT_KANBAN.md"):
    if not os.path.exists(board):
        fail(f"no {board} in {os.getcwd()}")
    row = re.compile(rf"^- \[[ x~]\] \*\*{tid}\*\*.*$", re.M).search(open(board, encoding="utf-8").read())
    if not row:
        fail(f"{tid}: no row in {board}")
    line = row.group(0)
    field = FIELD.search(line)
    if field:
        return tid, known(field.group(1))
    c = re.search(r"\|\s*(C\d)\s*\|", line)
    r = re.search(r"Risk:\s*(\w+)", line)
    if not (c and r):
        fail(f"{tid}: its row names no Complexity or Risk")
    return tid, default(c.group(1), r.group(1))


def resolve(ref):
    """A guide path; or a ticket ID: the guide's Model field, then the row's, then labels."""
    if not TICKET.match(ref):
        return from_guide(ref)
    tid = ref.upper()
    path = os.path.join("tasks", f"TASK_GUIDE_{tid}.md")
    if os.path.exists(path):
        _, field, labels = guide_field(path)
        if field:
            return tid, field
        if not os.path.exists("PROJECT_KANBAN.md") and labels:
            return tid, labels
    return from_board(tid)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pick")
    p.add_argument("--complexity", required=True)
    p.add_argument("--risk", required=True)
    p.add_argument("--override")
    for name in ("of", "start", "check"):
        s = sub.add_parser(name)
        s.add_argument("ref", help="a TASK_GUIDE path or a ticket ID read from PROJECT_KANBAN.md")
        if name == "check":
            s.add_argument("--running", required=True)
    a = ap.parse_args(argv)

    if a.cmd == "pick":
        print(known(a.override) if a.override else default(a.complexity, a.risk))
        return 0
    tid, model = resolve(a.ref)
    if a.cmd == "of":
        print(model)
    elif a.cmd == "start":
        print(f'claude --model {model} "Work ticket {tid}"')
    elif re.sub(r"\[.*\]$", "", a.running) != model:
        print(f"{tid} names {model}, but this session runs on {a.running}: "
              f"restart with `claude --model {model}`, or go on and note it")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
