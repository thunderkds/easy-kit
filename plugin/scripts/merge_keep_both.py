#!/usr/bin/env python3
"""Resolve a stopped merge of `PROJECT_KANBAN.md` and `memory/learnings.md`, keeping both sides (T424).

Run it from the checkout whose `git merge` stopped:

    python3 scripts/merge_keep_both.py

It reads the three index stages of each of the two files (`:1:` base, `:2:` ours, `:3:` theirs).

- `PROJECT_KANBAN.md` merges by task ID. A row is a line `- [ ] **T<digits>** ...` (also `[x]`, `[~]`),
  or a `## Blocked` table line `| T<digits> | ...` (keyed apart from the board rows). A row that only
  one side added, changed, moved or deleted takes that side; a row both sides changed differently
  (text or section) is a real conflict. Other lines merge by the plain three-way rule. The
  `**Last updated**` line takes the later date.
- `memory/learnings.md` merges by a line union that keeps every line each side added (review R1 P0:
  not `git merge-file --union`, which writes a shared ending of both sides' entries once); then a
  bullet that the union wrote more often than either side has it (a bullet both sides added) is
  kept once. Only bullets are de-duplicated.

A file it resolves fully is written and staged (`git add`). A real conflict leaves the file as git
wrote it, not staged, and exits 1 with the task IDs. Other conflicted files are named, never touched.
No git attribute line and no git setting are used (owner, 2026-12-14).
"""
import difflib
import os
import re
import subprocess
import sys
from collections import Counter

BOARD = "PROJECT_KANBAN.md"
LEARNINGS = "memory/learnings.md"
BOARD_ROW = re.compile(r"^- \[[ x~]\] \*\*(T\d+)\*\*")
TABLE_ROW = re.compile(r"^\| (T\d+) \|")
LAST_UPDATED = re.compile(r"^\*\*Last updated\*\*:")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class Conflict(Exception):
    """A change only a person can settle; the file is left as git wrote it."""


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True)


def stage_text(root, stage, path):
    """The file at one index stage as text, or None when the stage is absent."""
    result = git(root, "show", f":{stage}:{path}")
    if result.returncode != 0:
        return None
    return result.stdout.decode("utf-8", "surrogateescape")


def split_lines(text):
    text = text.replace("\r\n", "\n")
    lines = text.split("\n") if text else []
    if text.endswith("\n"):
        lines.pop()
    return lines


def join_lines(lines, like):
    """Join with the line end and final newline of `like` (the current side)."""
    eol = "\r\n" if "\r\n" in like else "\n"
    text = eol.join(lines)
    return text + eol if like.endswith("\n") and lines else text


def row_key(line):
    m = BOARD_ROW.match(line)
    if m:
        return ("row", m.group(1))
    m = TABLE_ROW.match(line)
    return ("table", m.group(1)) if m else None


def parse_board(lines):
    """-> (tokens, rows). A token is ("R", key), ("U",) for `**Last updated**`, or ("L", line);
    rows maps key -> (heading the row stands under, row text)."""
    tokens, rows, heading = [], {}, None
    for line in lines:
        if line.startswith("#"):
            heading = line
        key = row_key(line)
        if key:
            if key in rows:
                raise Conflict(f"{key[1]} stands twice on one side")
            rows[key] = (heading, line)
            tokens.append(("R", key))
        elif LAST_UPDATED.match(line):
            tokens.append(("U",))
        else:
            tokens.append(("L", line))
    return tokens, rows


def three_way(base, ours, theirs):
    if ours == theirs or theirs == base:
        return ours
    if ours == base:
        return theirs
    raise Conflict


def merge_rows(base, ours, theirs):
    """Key -> (heading, text) of every row the result keeps; Conflict names each task ID both
    sides changed differently (text, section, or one deleted and one changed)."""
    final, clashes = {}, []
    for key in sorted(set(base) | set(ours) | set(theirs)):
        try:
            value = three_way(base.get(key), ours.get(key), theirs.get(key))
        except Conflict:
            clashes.append(key[1])
            continue
        if value is not None:
            final[key] = value
    if clashes:
        raise Conflict(", ".join(clashes) + " changed differently on both sides")
    return final


def keep_final_rows(tokens, rows, final):
    """Drop each row token the result does not keep at this place: a deleted row, or a row the
    result keeps in another section (a move), so a move is an add on one side only."""
    return [t for t in tokens
            if t[0] != "R" or (t[1] in final and final[t[1]][0] == rows[t[1]][0])]


def matches(a, b):
    out = {}
    for i, j, size in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(size):
            out[i + k] = j + k
    return out


def merge_chunk(base, ours, theirs):
    if ours == base:
        return theirs
    if theirs == base or ours == theirs:
        return ours
    if all(t[0] == "R" for t in base + ours + theirs):
        return ours + [t for t in theirs if t not in ours]  # rows added at one place: keep both
    token = next((t for t in ours + theirs if t not in base), (ours + theirs + base)[0])
    shown = {"R": lambda: token[1][1], "L": lambda: token[1]}.get(token[0], lambda: "**Last updated**")()
    raise Conflict(f"lines that are not task rows changed on both sides, near: {shown!r}")


def diff3(base, ours, theirs):
    """Three-way merge of token lists, synchronised on base tokens both sides kept."""
    to_ours, to_theirs = matches(base, ours), matches(base, theirs)
    out, i, io, it = [], 0, 0, 0
    while True:
        k = i
        while k < len(base) and not (k in to_ours and k in to_theirs):
            k += 1
        if k == len(base):
            out += merge_chunk(base[i:], ours[io:], theirs[it:])
            return out
        jo, jt = to_ours[k], to_theirs[k]
        out += merge_chunk(base[i:k], ours[io:jo], theirs[it:jt])
        out.append(base[k])
        i, io, it = k + 1, jo + 1, jt + 1


def later_last_updated(*lines):
    """The `**Last updated**` line with the later date (the current side on a tie)."""
    present = [line for line in lines if line is not None]
    if not present:  # review R1 P3: a board with no `**Last updated**:` line on either side
        return None
    return max(present, key=lambda line: DATE.findall(line)[:1])


def resolve_board(base_text, ours_text, theirs_text):
    versions = [split_lines(t) for t in (base_text, ours_text, theirs_text)]
    parsed = [parse_board(v) for v in versions]
    final = merge_rows(*(rows for _, rows in parsed))
    base, ours, theirs = (keep_final_rows(tokens, rows, final) for tokens, rows in parsed)
    stamp = later_last_updated(*(next((line for line in v if LAST_UPDATED.match(line)), None)
                                 for v in versions[1:]))
    out, placed = [], set()
    for token in diff3(base, ours, theirs):
        if token[0] == "R":
            if token[1] in placed:
                continue
            placed.add(token[1])
            line = final[token[1]][1]
        else:
            line = stamp if token[0] == "U" else token[1]
            if line is None:  # R1 P3: both sides dropped the `**Last updated**:` line
                continue
        out.append(line)
    # Safety check: every kept row once, in the section the merge chose; nothing else.
    seen, heading = {}, None
    for line in out:
        if line.startswith("#"):
            heading = line
        key = row_key(line)
        if key:
            seen[key] = seen.get(key, ()) + (heading,)
    wrong = sorted({k[1] for k in set(seen) | set(final)
                    if k not in final or seen.get(k) != (final[k][0],)})
    if wrong:
        raise Conflict(f"{', '.join(wrong)} would not stand once in its section")
    return join_lines(out, ours_text)


def union_lines(base, ours, theirs):
    """Review R1 P0: a line union that keeps every line each side added. `git merge-file --union`
    writes a run both sides end with only once, so two entries ending in the same `**Files**:` line
    or fence lost one. Where both sides changed the same place: all of ours, then all of theirs but
    a bullet ours added there too."""
    to_ours, to_theirs = matches(base, ours), matches(base, theirs)
    out, i, io, it = [], 0, 0, 0
    while True:
        k = i
        while k < len(base) and not (k in to_ours and k in to_theirs):
            k += 1
        jo, jt = (to_ours[k], to_theirs[k]) if k < len(base) else (len(ours), len(theirs))
        b, o, th = base[i:k], ours[io:jo], theirs[it:jt]
        if o == b:
            out += th
        elif th == b or o == th:
            out += o
        else:
            out += o + [line for line in th if not (line.startswith("- ") and line in o)]
        if k == len(base):
            return out
        out.append(base[k])
        i, io, it = k + 1, jo + 1, jt + 1


def resolve_learnings(base_text, ours_text, theirs_text):
    base, ours, theirs = (split_lines(t.replace("\r\n", "\n")) for t in (base_text, ours_text, theirs_text))
    merged = union_lines(base, ours, theirs)
    ours_count, theirs_count = Counter(ours), Counter(theirs)
    out, written = [], Counter()
    for line in merged:
        if line.startswith("- ") and written[line] >= max(ours_count[line], theirs_count[line]):
            continue  # a bullet both sides added: keep it once (AC 5; review R1 P0: only bullets, never a
            # fence, `---` or `**Files**:` line that is common in the file)
        written[line] += 1
        out.append(line)
    return join_lines(out, ours_text)


RESOLVERS = {BOARD: resolve_board, LEARNINGS: resolve_learnings}


def unmerged_paths(root):
    """Path -> set of index stages present, for every file in conflict."""
    out = {}
    for entry in git(root, "ls-files", "-u", "-z").stdout.decode("utf-8", "surrogateescape").split("\0"):
        if "\t" in entry:
            info, path = entry.split("\t", 1)
            out.setdefault(path, set()).add(info.split()[2])
    return out


def resolve_one(root, path, stages):
    """Write and stage `path` when it resolves fully; return an error message otherwise."""
    if not {"2", "3"} <= stages:
        return "deleted on one side and changed on the other"
    target = os.path.join(root, path)
    if os.path.islink(target):
        return "the working-tree file is a symbolic link; not written"
    texts = [stage_text(root, n, path) for n in ("1", "2", "3")]
    if texts[1] is None or texts[2] is None:
        return "could not read the index stages"
    try:
        merged = RESOLVERS[path](texts[0] or "", texts[1], texts[2])
    except Conflict as exc:
        return str(exc)
    with open(target, "wb") as f:
        f.write(merged.encode("utf-8", "surrogateescape"))
    added = git(root, "add", "--", path)
    if added.returncode != 0:
        return "written, but git add failed: " + added.stderr.decode(errors="replace").strip()
    return None


def main():
    top = git(os.getcwd(), "rev-parse", "--show-toplevel")
    if top.returncode != 0:
        print("merge_keep_both: not inside a git checkout", file=sys.stderr)
        return 1
    root = top.stdout.decode().strip()
    conflicts = unmerged_paths(root)
    targets = [p for p in RESOLVERS if p in conflicts]
    others = sorted(p for p in conflicts if p not in RESOLVERS)
    if not targets:
        print(f"Nothing to resolve: no merge conflict in {BOARD} or {LEARNINGS}.")
    failed = False
    for path in targets:
        error = resolve_one(root, path, conflicts[path])
        if error:
            failed = True
            print(f"{path}: left for you (file as git wrote it, not staged): {error}")
        else:
            print(f"{path}: resolved, both sides kept; staged.")
    if others:
        print("Still in conflict, not handled by this script: " + ", ".join(others))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
